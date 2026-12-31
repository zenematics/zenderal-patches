Zenderal - Tharael Kill Move Fix
================================

Script-only fix for Enderal: Forgotten Stories' quest "Dark Corners of Our Mind".

At the end, when the Father speaks to Tharael, Tharael is meant to kill Brother Sorrow with a
dual-dagger kill move. The quest started that kill move without first making sure Tharael held both
daggers drawn, and when the animation is refused nothing happens: Tharael stood inside Brother
Sorrow, who stayed on his feet for the rest of the scene.

This replaces SureAI's quest script (_00E_FS_NQR05_Functions) with the same script, except that
Tharael now equips and draws his daggers before the kill move, the kill move is tried a second time
if refused, and if Brother Sorrow is somehow still standing afterwards Tharael kills him. Each step
is written to the Papyrus log, lines starting with [ZP Tharael kill move].

Source included in Scripts/Source. Original script by SureAI.
