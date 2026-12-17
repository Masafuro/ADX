package org.adx.verso2

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.Color
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbManager
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Build
import android.os.Bundle
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import com.hoho.android.usbserial.driver.CdcAcmSerialDriver
import com.hoho.android.usbserial.driver.ProbeTable
import com.hoho.android.usbserial.driver.UsbSerialDriver
import com.hoho.android.usbserial.driver.UsbSerialPort
import com.hoho.android.usbserial.driver.UsbSerialProber
import com.hoho.android.usbserial.util.SerialInputOutputManager
import java.io.File
import java.nio.charset.StandardCharsets
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.concurrent.Executors

class MainActivity : AppCompatActivity(), SerialInputOutputManager.Listener {

    companion object {
        private const val ACTION_USB_PERMISSION = "org.adx.verso2.USB_PERMISSION"
        private const val BAUD_RATE = 115200
        private val RATES = intArrayOf(5, 10, 20, 50, 100)
    }

    private lateinit var usbManager: UsbManager
    private var serialPort: UsbSerialPort? = null
    private var ioManager: SerialInputOutputManager? = null
    private val readExecutor = Executors.newSingleThreadExecutor()
    private val writeExecutor = Executors.newSingleThreadExecutor()

    private val lineBuffer = StringBuilder()

    // UI references
    private lateinit var tvStatus: TextView
    private lateinit var tvModeLabel: TextView
    private lateinit var tvBadges: TextView
    private lateinit var tvValue: TextView
    private lateinit var tvUnit: TextView
    private lateinit var tvAux: TextView
    private lateinit var tvMin: TextView
    private lateinit var tvMax: TextView
    private lateinit var tvAvg: TextView
    private lateinit var tvLogStatus: TextView
    private lateinit var cardReadout: LinearLayout
    private lateinit var trendGraph: TrendGraphView

    private lateinit var btnConnect: Button
    private lateinit var btnRate: Button
    private lateinit var btnHold: Button
    private lateinit var btnRel: Button
    private lateinit var btnClear: Button
    private lateinit var btnLogCsv: Button

    private lateinit var modeButtons: Map<String, Button>

    // State
    private var currentMode = "DCV"
    private var rateIdx = 2 // 20 Hz
    private var isHold = false
    private var relOffset: Double? = null
    private var lastNumericValue: Double? = null
    private var deviceIdStr = ""

    // Stats
    private var statMin = Double.POSITIVE_INFINITY
    private var statMax = Double.NEGATIVE_INFINITY
    private var statSum = 0.0
    private var statCount = 0L

    // CSV Logging
    private var isRecording = false
    private val csvRows = ArrayList<String>()

    // Continuity Beep (soft feedback on phone while using Pico simulator)
    private var toneGen: ToneGenerator? = null
    private var lastBeepMs = 0L

    private val usbReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            when (intent.action) {
                ACTION_USB_PERMISSION -> {
                    val granted = intent.getBooleanExtra(UsbManager.EXTRA_PERMISSION_GRANTED, false)
                    val device = getUsbDeviceExtra(intent)
                    if (granted && device != null) {
                        connectDevice(device)
                    } else {
                        tvStatus.text = "USB permission denied"
                    }
                }
                UsbManager.ACTION_USB_DEVICE_ATTACHED -> {
                    val device = getUsbDeviceExtra(intent)
                    if (device != null && serialPort == null) {
                        requestOrConnect(device)
                    }
                }
                UsbManager.ACTION_USB_DEVICE_DETACHED -> {
                    disconnectUsb("USB detached")
                }
            }
        }
    }

    @Suppress("DEPRECATION")
    private fun getUsbDeviceExtra(intent: Intent): UsbDevice? {
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            intent.getParcelableExtra(UsbManager.EXTRA_DEVICE, UsbDevice::class.java)
        } else {
            intent.getParcelableExtra(UsbManager.EXTRA_DEVICE)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        usbManager = getSystemService(Context.USB_SERVICE) as UsbManager
        try {
            toneGen = ToneGenerator(AudioManager.STREAM_MUSIC, 65)
        } catch (_: Exception) {
            toneGen = null
        }

        bindViews()
        setupListeners()
        updateModeButtonsUI()

        val filter = IntentFilter().apply {
            addAction(ACTION_USB_PERMISSION)
            addAction(UsbManager.ACTION_USB_DEVICE_ATTACHED)
            addAction(UsbManager.ACTION_USB_DEVICE_DETACHED)
        }
        ContextCompat.registerReceiver(this, usbReceiver, filter, ContextCompat.RECEIVER_NOT_EXPORTED)

        // Auto-connect if launched via USB_DEVICE_ATTACHED or already plugged in
        findAndConnectFirstDevice(silentIfNone = true)
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        if (intent.action == UsbManager.ACTION_USB_DEVICE_ATTACHED) {
            val device = getUsbDeviceExtra(intent)
            if (device != null && serialPort == null) {
                requestOrConnect(device)
            }
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        try {
            unregisterReceiver(usbReceiver)
        } catch (_: Exception) {}
        disconnectUsb("Closed")
        toneGen?.release()
        readExecutor.shutdownNow()
        writeExecutor.shutdownNow()
    }

    private fun bindViews() {
        tvStatus = findViewById(R.id.tvStatus)
        tvModeLabel = findViewById(R.id.tvModeLabel)
        tvBadges = findViewById(R.id.tvBadges)
        tvValue = findViewById(R.id.tvValue)
        tvUnit = findViewById(R.id.tvUnit)
        tvAux = findViewById(R.id.tvAux)
        tvMin = findViewById(R.id.tvMin)
        tvMax = findViewById(R.id.tvMax)
        tvAvg = findViewById(R.id.tvAvg)
        tvLogStatus = findViewById(R.id.tvLogStatus)
        cardReadout = findViewById(R.id.cardReadout)
        trendGraph = findViewById(R.id.trendGraph)

        btnConnect = findViewById(R.id.btnConnect)
        btnRate = findViewById(R.id.btnRate)
        btnHold = findViewById(R.id.btnHold)
        btnRel = findViewById(R.id.btnRel)
        btnClear = findViewById(R.id.btnClear)
        btnLogCsv = findViewById(R.id.btnLogCsv)

        modeButtons = mapOf(
            "DCV" to findViewById(R.id.btnModeDcv),
            "ACV" to findViewById(R.id.btnModeAcv),
            "OHM" to findViewById(R.id.btnModeOhm),
            "CONT" to findViewById(R.id.btnModeCont),
            "DIODE" to findViewById(R.id.btnModeDiode)
        )
    }

    private fun setupListeners() {
        btnConnect.setOnClickListener {
            if (serialPort != null) {
                disconnectUsb("Disconnected by user")
            } else {
                findAndConnectFirstDevice(silentIfNone = false)
            }
        }

        btnRate.setOnClickListener {
            rateIdx = (rateIdx + 1) % RATES.size
            val hz = RATES[rateIdx]
            btnRate.text = "$hz Hz"
            sendCommand("RATE $hz")
        }

        btnHold.setOnClickListener {
            isHold = !isHold
            btnHold.setTextColor(if (isHold) Color.parseColor("#F59E0B") else Color.parseColor("#E2E8F0"))
            updateBadges(isSim = false, isCont = false, isOl = false)
        }

        btnRel.setOnClickListener {
            if (relOffset != null) {
                relOffset = null
                btnRel.setTextColor(Color.parseColor("#E2E8F0"))
            } else if (lastNumericValue != null) {
                relOffset = lastNumericValue
                btnRel.setTextColor(Color.parseColor("#38BDF8"))
                resetStatsAndGraph()
            } else {
                Toast.makeText(this, "No numeric reading to zero", Toast.LENGTH_SHORT).show()
            }
        }

        btnClear.setOnClickListener {
            resetStatsAndGraph()
        }

        btnLogCsv.setOnClickListener {
            if (!isRecording) {
                csvRows.clear()
                csvRows.add("timestamp_ms,mode,value,unit,aux,flags")
                isRecording = true
                btnLogCsv.text = "STOP"
                btnLogCsv.setTextColor(Color.parseColor("#10B981"))
                Toast.makeText(this, "CSV logging started", Toast.LENGTH_SHORT).show()
            } else {
                isRecording = false
                btnLogCsv.text = "REC CSV"
                btnLogCsv.setTextColor(Color.parseColor("#F87171"))
                exportCsv()
            }
        }

        for ((mode, btn) in modeButtons) {
            btn.setOnClickListener {
                selectMode(mode)
            }
        }
    }

    private fun selectMode(mode: String) {
        currentMode = mode
        relOffset = null
        btnRel.setTextColor(Color.parseColor("#E2E8F0"))
        isHold = false
        btnHold.setTextColor(Color.parseColor("#E2E8F0"))
        resetStatsAndGraph()
        updateModeButtonsUI()
        sendCommand("MODE $mode")
    }

    private fun updateModeButtonsUI() {
        val accent = modeColor(currentMode)
        tvModeLabel.text = when (currentMode) {
            "DCV" -> "DC VOLTAGE"
            "ACV" -> "AC VOLTAGE (RMS)"
            "OHM" -> "RESISTANCE"
            "CONT" -> "CONTINUITY"
            "DIODE" -> "DIODE Vf"
            else -> currentMode
        }
        tvModeLabel.setTextColor(accent)
        tvUnit.setTextColor(accent)
        trendGraph.setAccentColor(accent)

        for ((m, btn) in modeButtons) {
            val active = (m == currentMode)
            btn.setBackgroundColor(if (active) accent else Color.parseColor("#1E293B"))
            btn.setTextColor(if (active) Color.parseColor("#0B0F14") else Color.parseColor("#CBD5E1"))
        }
    }

    private fun modeColor(mode: String): Int = when (mode) {
        "DCV" -> Color.parseColor("#10B981")
        "ACV" -> Color.parseColor("#38BDF8")
        "OHM" -> Color.parseColor("#F59E0B")
        "CONT" -> Color.parseColor("#22C55E")
        "DIODE" -> Color.parseColor("#A78BFA")
        else -> Color.parseColor("#10B981")
    }

    private fun resetStatsAndGraph() {
        statMin = Double.POSITIVE_INFINITY
        statMax = Double.NEGATIVE_INFINITY
        statSum = 0.0
        statCount = 0L
        trendGraph.clear()
        tvMin.text = "MIN --"
        tvMax.text = "MAX --"
        tvAvg.text = "AVG --"
        tvLogStatus.text = if (isRecording) "REC: ${csvRows.size - 1}" else "SAMPLES: 0"
    }

    private fun buildProber(): UsbSerialProber {
        val customTable = ProbeTable().apply {
            // Raspberry Pi Pico / RP2040 / RP2350 / RP2354 USB CDC PIDs
            addProduct(0x2E8A, 0x000A, CdcAcmSerialDriver::class.java)
            addProduct(0x2E8A, 0x0005, CdcAcmSerialDriver::class.java)
            addProduct(0x2E8A, 0x0009, CdcAcmSerialDriver::class.java)
            addProduct(0x2E8A, 0x000B, CdcAcmSerialDriver::class.java)
            addProduct(0x2E8A, 0x000F, CdcAcmSerialDriver::class.java)
        }
        return UsbSerialProber(customTable)
    }

    private fun findDriverForDevice(device: UsbDevice): UsbSerialDriver? {
        buildProber().probeDevice(device)?.let { return it }
        UsbSerialProber.getDefaultProber().probeDevice(device)?.let { return it }
        // Fallback: force CDC-ACM if interface looks like CDC
        for (i in 0 until device.interfaceCount) {
            if (device.getInterface(i).interfaceClass == 2) {
                return CdcAcmSerialDriver(device)
            }
        }
        return null
    }

    private fun findAndConnectFirstDevice(silentIfNone: Boolean) {
        val devices = usbManager.deviceList.values
        val target = devices.firstOrNull { findDriverForDevice(it) != null }
        if (target == null) {
            if (!silentIfNone) {
                tvStatus.text = "No USB CDC device found (check OTG cable)"
                Toast.makeText(this, "USB device not found", Toast.LENGTH_SHORT).show()
            }
            return
        }
        requestOrConnect(target)
    }

    private fun requestOrConnect(device: UsbDevice) {
        if (usbManager.hasPermission(device)) {
            connectDevice(device)
        } else {
            val intent = Intent(ACTION_USB_PERMISSION).setPackage(packageName)
            val flags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                PendingIntent.FLAG_MUTABLE
            } else {
                0
            }
            val pi = PendingIntent.getBroadcast(this, 0, intent, flags)
            tvStatus.text = "Requesting USB permission..."
            usbManager.requestPermission(device, pi)
        }
    }

    private fun connectDevice(device: UsbDevice) {
        val driver = findDriverForDevice(device)
        if (driver == null || driver.ports.isEmpty()) {
            tvStatus.text = "Unsupported USB device"
            return
        }
        val connection = usbManager.openDevice(device)
        if (connection == null) {
            tvStatus.text = "Failed to open USB device"
            return
        }
        try {
            val port = driver.ports[0]
            port.open(connection)
            port.setParameters(BAUD_RATE, 8, UsbSerialPort.STOPBITS_1, UsbSerialPort.PARITY_NONE)
            // Crucial for Raspberry Pi Pico SDK stdio_usb_connected()!
            port.dtr = true
            port.rts = true

            serialPort = port
            lineBuffer.setLength(0)

            val mgr = SerialInputOutputManager(port, this)
            ioManager = mgr
            readExecutor.submit(mgr)

            btnConnect.text = "DISCONNECT"
            btnConnect.setBackgroundColor(Color.parseColor("#EF4444"))
            btnConnect.setTextColor(Color.WHITE)
            tvStatus.text = "CONNECTED (${String.format(Locale.US, "%04X:%04X", device.vendorId, device.productId)})"

            // Initial handshake & sync settings
            sendCommand("ID?")
            sendCommand("MODE $currentMode")
            sendCommand("RATE ${RATES[rateIdx]}")
            sendCommand("STREAM 1")
        } catch (e: Exception) {
            disconnectUsb("Open error: ${e.message}")
        }
    }

    private fun disconnectUsb(reason: String) {
        try {
            ioManager?.listener = null
            ioManager?.stop()
        } catch (_: Exception) {}
        ioManager = null

        try {
            serialPort?.close()
        } catch (_: Exception) {}
        serialPort = null

        runOnUiThread {
            btnConnect.text = "CONNECT"
            btnConnect.setBackgroundColor(Color.parseColor("#10B981"))
            btnConnect.setTextColor(Color.parseColor("#0B0F14"))
            tvStatus.text = "DISCONNECTED — $reason"
        }
    }

    private fun sendCommand(cmd: String) {
        val port = serialPort ?: return
        val bytes = "$cmd\n".toByteArray(StandardCharsets.UTF_8)
        writeExecutor.execute {
            try {
                port.write(bytes, 500)
            } catch (_: Exception) {}
        }
    }

    override fun onNewData(data: ByteArray) {
        val chunk = String(data, StandardCharsets.UTF_8)
        synchronized(lineBuffer) {
            lineBuffer.append(chunk)
            while (true) {
                val nl = lineBuffer.indexOf("\n")
                if (nl < 0) break
                val line = lineBuffer.substring(0, nl)
                lineBuffer.delete(0, nl + 1)
                if (line.isNotBlank()) {
                    handleIncomingLine(line)
                }
            }
            if (lineBuffer.length > 2048) {
                lineBuffer.setLength(0)
            }
        }
    }

    override fun onRunError(e: Exception) {
        disconnectUsb("IO error: ${e.message}")
    }

    private fun handleIncomingLine(line: String) {
        when (val parsed = VersoProtocol.parseLine(line)) {
            is VersoLine.Ok -> {
                if (parsed.payload.startsWith("ID,")) {
                    deviceIdStr = parsed.payload.substring(3)
                    runOnUiThread {
                        tvStatus.text = "CONNECTED — $deviceIdStr"
                    }
                }
            }
            is VersoLine.Data -> {
                val f = parsed.frame
                if (isRecording) {
                    val vStr = f.value?.toString() ?: "OL"
                    csvRows.add("${f.timestampMs},${f.mode},$vStr,${f.unit},${f.aux},${f.flags}")
                }
                runOnUiThread {
                    renderMeasurement(f)
                }
            }
            else -> {}
        }
    }

    private fun renderMeasurement(f: MeasurementFrame) {
        if (isHold) return
        // Ignore stale in-flight frames from previous mode during mode transition
        if (f.mode != currentMode) return

        // Update continuity beep if active
        if (f.mode == "CONT" && (f.isContinuity || f.aux >= 0.5)) {
            val now = System.currentTimeMillis()
            if (now - lastBeepMs > 180L) {
                lastBeepMs = now
                toneGen?.startTone(ToneGenerator.TONE_PROP_BEEP, 120)
            }
        }

        updateBadges(f.isSimulated, f.isContinuity, f.isOverload, f.isOvervoltage)

        if (f.isOverload || f.value == null) {
            lastNumericValue = null
            tvValue.text = if (f.isOvervoltage) "OV!" else "OL"
            tvUnit.text = prettyUnit(f.unit)
            tvAux.text = when {
                f.isOvervoltage -> "LIVE VOLTAGE DETECTED — PROTECTED"
                f.mode == "CONT" -> "OPEN CIRCUIT"
                else -> "OVER RANGE"
            }
            return
        }

        val raw = f.value
        lastNumericValue = raw
        val displayVal = if (relOffset != null) raw - relOffset!! else raw

        val (formattedNum, formattedUnit) = formatValueAndUnit(displayVal, f.mode, f.unit)
        tvValue.text = formattedNum
        tvUnit.text = formattedUnit

        tvAux.text = when (f.mode) {
            "ACV" -> String.format(Locale.US, "FREQ: %.2f Hz", f.aux)
            "CONT" -> if (f.isContinuity) "CONTINUITY DETECTED (BUZZER ON)" else "NO CONTINUITY"
            "DIODE" -> "Test ~0.5 mA / Open 2.52 V"
            else -> if (relOffset != null) String.format(Locale.US, "REL BASE: %.4f", relOffset) else "TS: ${f.timestampMs} ms"
        }

        // Update stats & live trend
        if (displayVal < statMin) statMin = displayVal
        if (displayVal > statMax) statMax = displayVal
        statSum += displayVal
        statCount++

        val avg = statSum / statCount
        tvMin.text = String.format(Locale.US, "MIN %.4g", statMin)
        tvMax.text = String.format(Locale.US, "MAX %.4g", statMax)
        tvAvg.text = String.format(Locale.US, "AVG %.4g", avg)
        tvLogStatus.text = if (isRecording) "REC: ${csvRows.size - 1} rows" else "SAMPLES: $statCount"

        trendGraph.addSample(displayVal)
    }

    private fun updateBadges(isSim: Boolean, isCont: Boolean, isOl: Boolean, isOv: Boolean = false) {
        val parts = ArrayList<String>()
        if (isSim) parts.add("[SIM]")
        if (isHold) parts.add("[HOLD]")
        if (relOffset != null) parts.add("[REL]")
        if (isOv) parts.add("[OV!]")
        if (isCont) parts.add("[BEEP]")
        if (isOl) parts.add("[OL]")
        tvBadges.text = parts.joinToString(" ")
    }

    private fun prettyUnit(unit: String): String = when (unit) {
        "OHM" -> "Ω"
        "V_RMS" -> "Vrms"
        else -> unit
    }

    private fun formatValueAndUnit(v: Double, mode: String, unit: String): Pair<String, String> {
        if (mode == "OHM" || mode == "CONT") {
            val av = kotlin.math.abs(v)
            return when {
                av >= 1_000_000.0 -> String.format(Locale.US, "%.3f", v / 1_000_000.0) to "MΩ"
                av >= 1_000.0 -> String.format(Locale.US, "%.3f", v / 1_000.0) to "kΩ"
                else -> String.format(Locale.US, "%.2f", v) to "Ω"
            }
        }
        return String.format(Locale.US, "%+.4f", v) to prettyUnit(unit)
    }

    private fun exportCsv() {
        if (csvRows.size <= 1) {
            Toast.makeText(this, "No samples recorded", Toast.LENGTH_SHORT).show()
            return
        }
        try {
            val stamp = SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US).format(Date())
            val dir = getExternalFilesDir(null) ?: filesDir
            val file = File(dir, "verso2_$stamp.csv")
            file.writeText(csvRows.joinToString("\n") + "\n")
            Toast.makeText(this, "Saved ${csvRows.size - 1} rows:\n${file.name}", Toast.LENGTH_LONG).show()

            // Also offer text share for quick transfer
            val shareIntent = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_SUBJECT, "VERSO-2 Log $stamp")
                putExtra(Intent.EXTRA_TEXT, csvRows.take(500).joinToString("\n"))
            }
            startActivity(Intent.createChooser(shareIntent, "Share VERSO-2 CSV"))
        } catch (e: Exception) {
            Toast.makeText(this, "Save failed: ${e.message}", Toast.LENGTH_LONG).show()
        }
    }
}
