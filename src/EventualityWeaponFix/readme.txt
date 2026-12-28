Zenderal - Eventuality Weapon Fix
=================================

Script-only fix for Enderal: Forgotten Stories' quest "A Drop in an Ocean".

In the second eventuality the orb shows, an archer kills a copy of you. The copy is given a copy of
your armour and of the weapons you have equipped. When it dies it drops those weapons on the ground,
and only the copy was removed afterwards, so you could pick up a free duplicate of your weapon.

This replaces SureAI's quest script (_00E_FS_NQ01_Functions) with the same script plus three calls:
the weapons the copy drops can no longer be picked up, and they are deleted together with the copy
when the vision ends. Each step is written to the Papyrus log, lines starting with
[ZP Eventuality weapons].

Needs powerofthree's Papyrus Extender.

Source included in Scripts/Source. Original script by SureAI.
