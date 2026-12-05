package org.adx.verso2

data class MeasurementFrame(
    val timestampMs: Long,
    val mode: String,
    val value: Double?,   // null means OL (Overload / Open)
    val unit: String,
    val aux: Double,
    val flags: Int
) {
    val isOverload: Boolean get() = (flags and FLAG_OL) != 0 || value == null
    val isOvervoltage: Boolean get() = (flags and FLAG_OV) != 0
    val isContinuity: Boolean get() = (flags and FLAG_CONT) != 0
    val isSimulated: Boolean get() = (flags and FLAG_SIM) != 0

    companion object {
        const val FLAG_OL = 1 shl 0
        const val FLAG_OV = 1 shl 1
        const val FLAG_CONT = 1 shl 2
        const val FLAG_SIM = 1 shl 3
    }
}

sealed class VersoLine {
    data class Data(val frame: MeasurementFrame) : VersoLine()
    data class Ok(val payload: String) : VersoLine()
    data class Err(val reason: String) : VersoLine()
    data class Unknown(val raw: String) : VersoLine()
}

object VersoProtocol {
    fun parseLine(rawLine: String): VersoLine {
        val line = rawLine.trim()
        if (line.isEmpty()) return VersoLine.Unknown("")

        if (line.startsWith("OK,")) {
            return VersoLine.Ok(line.substring(3))
        }
        if (line.startsWith("ERR,")) {
            return VersoLine.Err(line.substring(4))
        }
        if (line.startsWith("D,")) {
            val parts = line.split(',')
            if (parts.size >= 7) {
                val ts = parts[1].toLongOrNull() ?: return VersoLine.Unknown(line)
                val mode = parts[2]
                val valStr = parts[3]
                val value = if (valStr.equals("OL", ignoreCase = true)) null else valStr.toDoubleOrNull()
                val unit = parts[4]
                val aux = parts[5].toDoubleOrNull() ?: 0.0
                val flags = parts[6].toIntOrNull() ?: 0
                return VersoLine.Data(MeasurementFrame(ts, mode, value, unit, aux, flags))
            }
        }
        return VersoLine.Unknown(line)
    }
}
