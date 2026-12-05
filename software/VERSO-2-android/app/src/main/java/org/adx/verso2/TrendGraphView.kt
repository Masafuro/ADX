package org.adx.verso2

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.Shader
import android.util.AttributeSet
import android.view.View
import java.util.Locale
import kotlin.math.abs
import kotlin.math.max

class TrendGraphView @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null,
    defStyleAttr: Int = 0
) : View(context, attrs, defStyleAttr) {

    private val maxPoints = 300
    private val values = ArrayDeque<Double>(maxPoints + 1)

    private var accentColor = Color.parseColor("#10B981")

    private val gridPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#1E293B")
        strokeWidth = 2f
        style = Paint.Style.STROKE
    }

    private val labelPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#64748B")
        textSize = 26f
        typeface = android.graphics.Typeface.MONOSPACE
    }

    private val linePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = accentColor
        strokeWidth = 4.5f
        style = Paint.Style.STROKE
        strokeJoin = Paint.Join.ROUND
        strokeCap = Paint.Cap.ROUND
    }

    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.FILL
    }

    private val linePath = Path()
    private val fillPath = Path()

    fun setAccentColor(color: Int) {
        accentColor = color
        linePaint.color = color
        invalidate()
    }

    fun addSample(v: Double) {
        if (v.isNaN() || v.isInfinite()) return
        if (values.size >= maxPoints) {
            values.removeFirst()
        }
        values.addLast(v)
        invalidate()
    }

    fun clear() {
        values.clear()
        invalidate()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val w = width.toFloat()
        val h = height.toFloat()
        if (w <= 0f || h <= 0f) return

        val padLeft = 10f
        val padRight = 10f
        val padTop = 30f
        val padBottom = 30f
        val plotW = w - padLeft - padRight
        val plotH = h - padTop - padBottom
        if (plotW <= 0f || plotH <= 0f) return

        // Horizontal grid lines (4 divisions)
        for (i in 0..4) {
            val y = padTop + plotH * (i / 4f)
            canvas.drawLine(padLeft, y, w - padRight, y, gridPaint)
        }
        // Vertical grid lines
        for (i in 1..4) {
            val x = padLeft + plotW * (i / 5f)
            canvas.drawLine(x, padTop, x, h - padBottom, gridPaint)
        }

        if (values.size < 2) {
            canvas.drawText("Waiting for data...", padLeft + 12f, h / 2f, labelPaint)
            return
        }

        var minVal = Double.POSITIVE_INFINITY
        var maxVal = Double.NEGATIVE_INFINITY
        for (v in values) {
            if (v < minVal) minVal = v
            if (v > maxVal) maxVal = v
        }

        val rawSpan = maxVal - minVal
        val minSpan = max(abs(maxVal) * 0.01, 0.01)
        val span = max(rawSpan, minSpan)
        val margin = span * 0.12
        val yMin = minVal - margin
        val yMax = maxVal + margin
        val yRange = yMax - yMin

        linePath.reset()
        fillPath.reset()

        val n = values.size
        val stepX = plotW / (maxPoints - 1).coerceAtLeast(1)
        val startX = padLeft + (maxPoints - n) * stepX

        var firstX = startX
        var lastX = startX
        values.forEachIndexed { idx, v ->
            val x = startX + idx * stepX
            val norm = ((v - yMin) / yRange).toFloat().coerceIn(0f, 1f)
            val y = padTop + plotH * (1f - norm)
            if (idx == 0) {
                firstX = x
                linePath.moveTo(x, y)
                fillPath.moveTo(x, padTop + plotH)
                fillPath.lineTo(x, y)
            } else {
                linePath.lineTo(x, y)
                fillPath.lineTo(x, y)
            }
            lastX = x
        }
        fillPath.lineTo(lastX, padTop + plotH)
        fillPath.close()

        val topFill = Color.argb(72, Color.red(accentColor), Color.green(accentColor), Color.blue(accentColor))
        val botFill = Color.argb(0, Color.red(accentColor), Color.green(accentColor), Color.blue(accentColor))
        fillPaint.shader = LinearGradient(0f, padTop, 0f, padTop + plotH, topFill, botFill, Shader.TileMode.CLAMP)

        canvas.drawPath(fillPath, fillPaint)
        canvas.drawPath(linePath, linePaint)

        // Y-axis max / min labels
        canvas.drawText(String.format(Locale.US, "%.4g", yMax), padLeft + 6f, padTop - 6f, labelPaint)
        canvas.drawText(String.format(Locale.US, "%.4g", yMin), padLeft + 6f, h - 6f, labelPaint)
    }
}
