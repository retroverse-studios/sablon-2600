; title.inc: the title screen, the kit's room 0. A jerboa on a dune, beside the marks it has made. ESPERON's, with
; another picture.
;
; Left and right choose who pokes the sand. Down is how it works. Fire sends a rainbow
; through the picture, and begins. There are six whole pictures, for the eye and the tail, each in a slice of its
; own with a copy of the kernel in front of it, in the same place: so the kernel can change slices as it runs.
; tools/title.py draws them. A picture is 63 rows, and the fixed slice draws the two lines of words under it.

TI_PICS = 6
TI_SAY_FRAMES = 200             ; how long a line of words stays
TI_RAIN = 40                    ; frames after fire before the light goes
TIP     = $F100                 ; the picture: 12 strips of 64 bytes

; Over the variables that the chart and the QR code use.
zc      = who                   ; the colour of each three rows
tlight  = who+TI_ZONES          ; how many of them are lit, from the ground up
tmode   = tlight+1              ; 0, or frames since fire
tsay    = tlight+2              ; the line of words
twait   = tlight+3              ; and for how long it has been up
tstep   = tlight+4              ; the look,
tlook   = tlight+5              ; and the frames it has left
teye    = tlight+6
ttick   = tlight+7
tslice  = tlight+8              ; the slice of the picture
        IF tslice >= ZPEND
            ECHO "the title's variables run into the next ones"
            ERR
        ENDIF

        MAC TITLE_KERNEL
        SUBROUTINE
        lda tslice
        sta $3F                 ; the next picture's copy goes on from here
        ldy #62
.row    sta WSYNC               ; ---- the even strips. ARCANON's loop, but from the cartridge and not from RAM
        ldx .zone,y             ; 4
        lda zc,x                ; 8
        sta COLUP0              ; 11
        sta.w COLUP1            ; 15
        lda TIP,y               ; 19
        sta GRP0                ; 22
        lda TIP+$80,y           ; 26
        sta GRP1                ; 29
        ldx TIP+$200,y          ; 33
        lda TIP+$100,y          ; 37
        sta GRP0                ; 40
        lda TIP+$180,y          ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda TIP+$280,y          ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        sta WSYNC               ; ---- 8 dots to the right, the odd strips
        sta HMOVE               ; 3
        lda TIP+$40,y           ; 7
        sta GRP0                ; 10
        lda TIP+$C0,y           ; 14
        sta GRP1                ; 17
        ldx TIP+$240,y          ; 21
        jsr Return              ; 33
        bit frame               ; 36
        lda TIP+$140,y          ; 40
        sta GRP0                ; 43
        lda TIP+$1C0,y          ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda TIP+$2C0,y          ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bpl .row+2              ; 76, the next line's 0
        lda #0                  ; a blank row, and then the words
        sta GRP0
        sta GRP1
        sta WSYNC
        jsr Return              ; long after the HMOVE that put the sprites back
        sta HMCLR
        jmp TwoLines
.zone
        include "title_zone.inc"
        IF >* != >.row
            ECHO "the title's kernel is over a page"
            ERR
        ENDIF
        ALIGN 256
        ENDM

TiKernel
        TITLE_KERNEL
        include "title_pic0.inc"

        SUBROUTINE
TiInit  lda rnd                 ; when fire is pressed decides the rest
        eor #$5A
        sta rnd
        lda rnd+2
        eor #$C3
        sta rnd+2
        lda #0
        ldx #TI_ZONES+8
.z      sta zc,x
        dex
        bpl .z
        sta state
        sta view
        sta loud
        lda #$1C                ; yellow: tools/ink.py has the rule
        sta ink
        lda #SL_MENU
        sta tslice
        ldx #0
; falls through
; TiSay: line X of the changing ones, over the option.
TiSay   lda TiInk,x
        sta ink+1
        lda TiSayLo,x
        sta one
        lda TiSayHi,x
        sta one+1
        ldx helper
        lda TiSayLo+TI_SAYS,x
        sta two
        lda TiSayHi+TI_SAYS,x
        sta two+1
        lda #0
        sta twait
        lda #4
        sta whalf
        rts

        SUBROUTINE
TiWork  cmp #0
        bne .draw
        jsr TiStir
        jsr Sound
        jsr TiInput
        jsr TiLive
        jsr TiColours
.draw   lda whalf               ; the next half of a line of words, if there is time: the game's Words
        beq .out
        TIME_LEFT TEXT_TICKS+6
        bcc .out
        dec whalf
        ldx whalf
        ldy #0
        cpx #2
        bcs .first
        ldy #two-one
.first  lda TiRow,x
        sta trow
        lda TiCol,x
        sta tcol
        clc
        adc one,y
        sta tptr
        lda one+1,y
        adc #0
        sta tptr+1
        lda #SL_MENU
        sta wslice
        jmp FarStr
.out    rts
TiRow   .byte 74, 74, 67, 67
TiCol   .byte 12, 0, 12, 0

        SUBROUTINE
TiStir  ldy #11                 ; the game's Stir
.step   lsr rnd+3
        ror rnd+2
        ror rnd+1
        ror rnd
        bcc .no
        lda rnd+3
        eor #$80
        sta rnd+3
        lda rnd+2
        eor #$20
        sta rnd+2
        lda rnd
        eor #$03
        sta rnd
.no     dey
        bne .step
        rts

; ---------------------------------------------------------------- the controls
        SUBROUTINE
TiInput lda tmode
        bne .going
        lda btnNew
        and #$81                ; fire, or RESET
        bne .fire
        lda btnNew              ; SELECT: the next choice
        and #$02
        bne .up
        lda joyNew
        and #$20                ; down: how it works
        bne .how
        lda joyNew
        and #$C0
        beq .r                  ; there are only two, so either way is the other
.up     lda helper
        eor #1
        sta helper
        lda #5
        ldx #12
        ldy #20
        jsr Noise
        ldx #0                  ; what fire does
        stx tsay
        jmp TiSay
.how    lda #ROOM_HOW
        sta nextroom
.r      rts
.fire   inc tmode
        rts
.going  inc tmode
        cmp #TI_RAIN
        bcs .shut
        and #3
        bne .r
        lda tmode               ; up the scale
        lsr
        eor #$1F
        tay
        lda #6
        ldx #12
        jmp Noise
.shut   dec tlight              ; and the light goes, from the top
        bpl .r
        inc tlight
        lda #S_POKE             ; GaInit goes to the state it finds
        sta state
        lda #ROOM_GAME
        sta nextroom
        rts

; ---------------------------------------------------------------- the light, the words, the fox
        SUBROUTINE
TiLive  lda tmode
        bne .eyes
        inc ttick
        lda ttick
        lsr
        bcs .say
        lda tlight
        cmp #TI_ZONES
        bcs .say
        inc tlight
.say    inc twait
        lda twait
        cmp #TI_SAY_FRAMES
        bcc .eyes
        ldx tsay
        inx
        cpx #TI_SAYS
        bcc .s
        ldx #0
.s      stx tsay
        jsr TiSay
.eyes   lda tlook
        beq .next
        dec tlook
        bpl .tail               ; always
.next   ldx tstep
        lda TiLook,x
        sta teye
        lda TiLong,x
        sta tlook
        inx
        cpx #TI_LOOKS
        bcc .l
        ldx #0
.l      stx tstep
.tail   lda ttick               ; two seconds still, and two of flicking
        bpl .down
        and #$10
        beq .down
        lda #3
        bne .put                ; always
.down   lda #0
.put    clc
        adc teye
        adc #SL_MENU
        sta tslice
        rts

        SUBROUTINE
TiColours
        ldx #TI_ZONES-1
.z      txa
        clc
        adc tlight
        cmp #TI_ZONES
        lda #0
        bcc .put
        lda tmode
        beq .own
        cpx #TI_SCENE
        bcc .own
        lsr
        sta keep
        txa
        clc
        adc keep
        asl
        asl
        asl
        asl
        ora #$0A
        bne .put                ; always
.own    lda TiHue,x
.put    sta zc,x
        dex
        bpl .z
        rts

        include "title_say.inc"
.n      SET 0
TiSayLo REPEAT TI_SAYS+TI_OPTIONS
        .byte <[TiWords+.n*24]
.n      SET .n+1
        REPEND
.n      SET 0
TiSayHi REPEAT TI_SAYS+TI_OPTIONS
        .byte >[TiWords+.n*24]
.n      SET .n+1
        REPEND
