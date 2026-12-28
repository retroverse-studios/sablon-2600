; SABLON for the Atari 2600: four figures of dots in the sand, and everything they add up to.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K banks
; of RAM. The game is one room: game.inc, sand.inc for the marks and read.inc for the reading. Its picture, fifteen figures of dots, is
; kept in a bank of RAM and drawn by a kernel of its own in the fixed slice, cart_fixed.inc,
; and the kit draws the two lines of words under it. tools/data.py writes the tables.

        processor 6502

SLICES          = 16            ; 32K, the least the kit's tools take for 3E. The last is the kit's fixed slice
SL_MENU         = 0             ; room 0: the shield
SL_SAY          = 1             ; the words
SL_SAND         = 2             ; the marks in the sand
SL_READ         = 3             ; the reading
SL_WORDS        = 4             ; and its words: 28 readings here, and 28 in the next
IN_SLICE        = 28
RAM_SHIELD      = 1             ; the RAM bank the shield is shown from

KIT_SCANLINES   = 1             ; a picture that does not flicker
KIT_NO_MULTIPLY = 1
KIT_NO_MULSA    = 1
KIT_NO_CELLS    = 1
KIT_NO_DOTS     = 1
KIT_NO_HELP     = 1
KIT_KEEP_SELECT = 1

        include "kit_defs.inc"

        org ROOMZP
        include "game_zp.inc"
ZPEND
        IF ZPEND > $F4
            ECHO "the variables leave under 12 bytes for the stack"
            ERR
        ENDIF

        seg code

        org SL_MENU * $800
        rorg $F000
        include "game.inc"
        include "shield.inc"
        ECHO "slice 0, the game:", [$F800 - *]d, "bytes free"

        org SL_SAY * $800
        rorg $F000
        include "say.inc"
        ECHO "slice 1, the words:", [$F800 - *]d, "bytes free"

        org SL_SAND * $800
        rorg $F000
        include "sand.inc"
        include "sandtab.inc"
        ECHO "slice 2, the sand:", [$F800 - *]d, "bytes free"

        org SL_READ * $800
        rorg $F000
        include "read.inc"
        include "readtab.inc"
        ECHO "slice 3, the reading:", [$F800 - *]d, "bytes free"

        org SL_WORDS * $800
        rorg $F000
        include "words0.inc"
        org [SL_WORDS+1] * $800
        rorg $F000
        include "words1.inc"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
