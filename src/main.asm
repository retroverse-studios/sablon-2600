; SABLON for the Atari 2600: four figures of dots in the sand, and everything they add up to.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K banks
; of RAM. The game is one room: game.inc, sand.inc for the marks and read.inc for the reading.
; The title is another room, title.inc, and so are the QR code for a phone, qr.inc, and how it works, how.inc. Its picture, fifteen figures of dots, is
; kept in a bank of RAM and drawn by a kernel of its own in the fixed slice, cart_fixed.inc,
; and the kit draws the two lines of words under it. tools/data.py writes the tables.

        processor 6502

SLICES          = 16            ; 32K, and every slice has something in it. The last is the kit's fixed slice
SL_GAME         = 0             ; room 3: the game
SL_SAY          = 1             ; the words
SL_SAND         = 2             ; the marks in the sand
SL_READ         = 3             ; the reading
SL_WORDS        = 4             ; and its words: 28 readings here, and 28 in the next
IN_SLICE        = 28
SL_QR           = 6             ; room 1: the QR code,
SL_QRPATH       = 7             ; and where its squares are
SL_HOW          = 8             ; room 2: how it works
SL_MENU         = 9             ; room 0: the title, and its other pictures in slices 10 to 14
ROOM_QR         = 1
ROOM_HOW        = 2
ROOM_GAME       = 3
HOW_BACK        = 0             ; where it goes back to
RAM_QR          = 2             ; the RAM bank it is shown from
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

        org SL_GAME * $800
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

        include "qr.inc"
        IF * > $F800
            ECHO "the QR code's slice is too long"
            ERR
        ENDIF

        org SL_QRPATH * $800
        rorg $F000
        include "qr_path.inc"

        org SL_HOW * $800
        rorg $F000
        include "how.inc"

        org SL_MENU * $800
        rorg $F000
        include "title.inc"
        ECHO "slice 9, the title:", [$F800 - *]d, "bytes free"
        MAC TITLE_PIC
        org [SL_MENU+{1}] * $800
        rorg $F000
        TITLE_KERNEL
        ENDM
        TITLE_PIC 1
        include "title_pic1.inc"
        TITLE_PIC 2
        include "title_pic2.inc"
        TITLE_PIC 3
        include "title_pic3.inc"
        TITLE_PIC 4
        include "title_pic4.inc"
        TITLE_PIC 5
        include "title_pic5.inc"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
