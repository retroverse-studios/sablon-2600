; sand.inc: poking marks in the sand. A slice of its own, called from the fixed slice by FarSand.
;
; Sixteen rows, four for each figure. Every tap of fire is a mark, from right to left, and a row ends when the
; tapping stops. Then the marks are joined in twos: if one is left over the number was odd. Nothing but
; the number of marks decides. The stick to the right has the console do the tapping, and so has the jerboa,
; once fire has woken it.

marks   = goesx                 ; nothing slides while there is sand, so four bytes are free
idle    = goesx+1               ; frames since the last tap
auto    = goesx+2               ; taps the console still has to make, and one
beat    = goesx+3               ; 0 while tapping; then frames since the row ended

FULL    = 16                    ; marks a row can hold
STOPPED = 45                    ; frames without a tap that end a row
FIRSTSQ = 38                    ; the square of the first mark

        SUBROUTINE
SandWork
        lda beat
        beq .taps
        jmp Beats
.taps   bit joy
        bmi .right
        lda helper              ; the jerboa goes on by itself after the first mark
        beq .you
        lda row
        ora marks
        bne .right
.you    lda joyNew
        and #$20                ; down ends the row at once
        beq .up
        lda marks
        beq .up
        jmp RowEnd
.up     asl tap
        bcs Poke
        lda marks
        beq .empty
        lda btn
        bmi .hold
        inc idle
        lda idle
        cmp #STOPPED
        bcc .r
        jmp RowEnd
.r      rts
.empty  lda row                 ; an empty row waits, but the first of all goes back to the title after two minutes
        ora frame
        bne .r
        inc idle
        lda idle
        cmp #28
        bne .r
        lda #ROOM_MENU
        sta nextroom
        rts
.hold   lda #0
        sta idle
        rts
.right  lda auto
        bne .have
        lda rnd
        and #7
        clc
        adc #4                  ; 3 to 10 marks, as many odd as even
        sta auto
.have   lda frame
        lsr
        bcs .r
        dec auto
        bne Poke
        jmp RowEnd
; falls through
Poke    lda row                 ; the first of all: how a row ends, instead of the question
        ora marks
        bne .told
        ldx helper
        lda SdTellLo,x
        sta one
        lda SdTellHi,x
        sta one+1
        lda SdTellLo+2,x
        sta two
        lda SdTellHi+2,x
        sta two+1
        lda SdTellInk,x
        sta ink+1
        lda #$0E
        sta ink
        lda #4
        sta whalf
.told   lda #0
        sta idle
        jsr NextSq
        jsr Light
        inc marks
        jsr MidOut
        lda #6
        ldx #8
        ldy #6
        jsr Noise
        lda marks
        cmp #FULL
        beq RowEnd
; falls through
; Cursor: a white dot where the next mark will be.
Cursor  jsr NextSq
        tya
        asl
        asl
        sec
        sbc #5
        sta flyx+2
        ldy row
        lda SdBottom,y
        sta flyy+2
        lda #%00110000
        bne ShowCur             ; always

RowEnd  lda #1
        sta beat
        lda #0
ShowCur sta shape
        lda #0
        sta shape+1
        sta flyy+3
        jmp FlyOut

; NextSq: Y is the square of the next mark.
NextSq  lda marks
        asl
; falls through
Across  eor #$FF                ; the square A to the left of the first
        sec
        adc #FIRSTSQ
        tay
        rts

Light   ldx SdByte,y            ; light square Y of line6
        lda SdBit,y
        ora line6,x
        sta line6,x
        rts

; MidOut: line6 to the middle four lines of this row.
MidOut  ldy row
        ldx SdBottom,y
        inx
        txa
        tay
        ldx #4
        jmp RowOut

None    ldx #5
        lda #0
.n      sta line6,x
        dex
        bpl .n
        rts

        SUBROUTINE
Beats   inc beat
        cmp #1
        beq Join
        cmp #8
        beq Count
        cmp #14
        bcc .r
        jmp NextRow

; Join: the marks in twos, touching, and the words that say how many.
Join    jsr None
        ldx marks
        dex
.each   stx keep
        txa
        and #$FE                ; four squares for each two, and one for the odd one
        asl
        sta t0
        txa
        and #1
        ora t0
        jsr Across
        jsr Light
        ldx keep
        dex
        bpl .each
        jsr MidOut
        ldx marks
        lda SdSayLo-1,x
        sta two
        lda SdSayHi-1,x
        sta two+1
        lda #$0E
        sta ink
        lda whalf               ; the upper line may still be on its way
        cmp #2
        bcs .words
        lda #2
        sta whalf
.words  ldx #8
; falls through
Hurry   lda helper              ; the stick is to the right, or the jerboa has it: on to beat X
        bne .skip
        lda joy
        bpl .r
.skip   stx beat
.r      rts

; Count: what is left over, one dot or two, on the left; and the figure has another row.
Count   lda row
        lsr
        lsr
        tax
        lda marks
        lsr
        rol figs,x
        lda marks
        lsr
        ldx #$40                ; one dot
        ldy #12
        bcs .odd
        ldx #$A0                ; two
        ldy #19
.odd    stx line6
        lda #8
        ldx #4
        jsr Noise
        jsr MidOut
        ldx #5                  ; a dot is a line taller than a mark at each end
        lda #0
.n      sta line6,x
        dex
        bne .n
        ldy row
        lda SdBottom,y
        pha
        tay
        inx
        jsr RowOut
        pla
        clc
        adc #DOT-1
        tay
        ldx #1
        jsr RowOut
        jsr Under
        ldx #14
        bne Hurry               ; always

; Under: a line under a figure that is done, but for the last.
Under   lda row
        and #3
        cmp #3
        bne .no
        ldy row
        cpy #15
        beq .no
        ldx #5
        lda #$FF
.l      sta line6,x
        dex
        bpl .l
        lda #$E0                ; squares 1 to 38, as wide as the marks and the figures
        sta line6
        lda #$7F
        sta line6+5
        lda #$F0                ; four squares in this byte, the high bits
        sta line6+3
        lda SdBottom,y
        sec
        sbc #3
        tay
        ldx #2
        jmp RowOut
.no     rts

NextRow ldx row
        cpx #15
        bne .on
        cmp #60                 ; the last one stays a moment
        bcs .on
        rts
.on     inc row
        jsr None
        sta marks
        sta idle
        sta auto
        sta beat
        lda row
        cmp #16
        beq .done
        jmp Cursor
.done   lda #S_SAND             ; to the chart, by way of an empty screen
        sta next
        lda #S_CLEAN
        sta state
        sta clock
        sta tap
        rts
