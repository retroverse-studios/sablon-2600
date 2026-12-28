; game.inc: the game. The kit's room 0. The marks in the sand are in sand.inc.
;
; Four figures of dots come from the sand. Row 1 of each, stacked, is a fifth, and so on to four more, and
; then each pair is added, a row at a time, until one figure is left: the
; Judge. Every sum is done before anything is shown, and what is seen is
; those sums being uncovered, in 36 steps. Fire stops and goes on again, and the stick
; goes back or forward a step.

S_CLEAN = 0                     ; the RAM is being cleared, for state `next`. The kernel draws nothing
S_TITLE = 1
S_POKE  = 2                     ; marks in the sand
S_SAND  = 3                     ; the first four figures come to the chart, a row at a time
S_RUN   = 4                     ; the other eleven: `step`
S_JUDGE = 5
S_READ  = 6                     ; the reading, a place at a time
S_ALL   = 7                     ; and all of it
S_END   = 8                     ; the chart again, and what next?

TURNS   = 8                     ; steps 0 to 7 make the Daughters, two rows each,
STEPS   = 36                    ; and 8 to 35 the other seven, one row each

MOTHERS = 4                     ; figures 0 to 3, 4 to 7 the Daughters,
CHILD   = 8                     ; and 8 to 14, each from two above it
JUDGE   = 14

        SUBROUTINE
GaInit  lda state               ; back from the QR code: it says where to
        bne .back
        lda #$5A                ; when fire is pressed decides the rest
        sta rnd
        lda #$C3
        sta rnd+2
        lda #S_TITLE
.back   pha
        lda #$FF
        sta shown
        sta shown+1
        lda #0
        sta moving
        sta land
        sta loud
        sta whalf
        sta qn
        sta paused
        sta held
        lda #STEPS
        sta step
        pla
Wipe    sta next                ; clear the screen, and then state A
        lda #0
        sta view
        lda #S_CLEAN
; falls through
Go      sta state               ; begin state A
        lda #0
        sta clock
        sta tap
        rts

        SUBROUTINE
GaWork  cmp #0
        bne .under
        bit view
        bvs Words               ; no picture: the kit has put the sprites where words need them
        lda flyx+2              ; before the picture: the sprites to their places
        ldx #0
        jsr PosObject
        lda flyx+3
        ldx #1
        jsr PosObject
        sta WSYNC
        sta HMOVE
        jsr Return              ; the HM registers are left alone for 24 cycles
        jsr Return
        sta HMCLR
        ldx #<Plain
        ldy #>Plain
        lda state
        cmp #S_POKE
        bne .chart
        ldx #<InSand
        ldy #>InSand
.chart  lda view
        beq .plain
        ldx #<Big
        ldy #>Big
.plain  stx glow
        sty glow+1
        jmp Words
.under  inc clock               ; after it: the game's thinking
        bne .go
        dec clock               ; it stops at 255
.go     jsr Stir
        jsr Sound
        lda btnNew              ; a press waits here until something looks
        and #$80
        ora tap
        sta tap
        lda btnNew
        lsr
        bcc .play
        lda state
        beq .play
        jsr Begin               ; and nothing more this frame: its clock is 0
        jmp Words
.play   jsr Play
; falls through

; Words: the next half of a line of words, if there is one to draw, and time.
        SUBROUTINE
Words   lda whalf
        beq .out
        TIME_LEFT TEXT_TICKS+6
        bcc .out
        dec whalf
        ldx whalf
        ldy #0
        cpx #2
        bcs .first
        ldy #two-one
.first  lda WordRow,x
        sta trow
        lda WordCol,x
        sta tcol
        clc
        adc one,y
        sta tptr
        lda one+1,y
        adc #0
        sta tptr+1
        lda #SL_SAY
        sta wslice
        jmp FarStr
.out    rts
WordRow .byte 74, 74, 67, 67
WordCol .byte 12, 0, 12, 0

; Tell: put the pair of lines X of Said on the screen.
        SUBROUTINE
Tell    lda SayUp,x
        sta ink+1
        lda SayDown,x
        sta ink
        lda SayLo,x
        sta one
        clc
        adc #24
        sta two
        lda SayHi,x
        sta one+1
        adc #0
        sta two+1
        lda #4
        sta whalf
        rts

        SUBROUTINE
Play    lda qn                  ; a row is to be drawn again: nothing else happens
        beq .free
        dec qn
        ldx qat
        inc qat
        jmp DrawRow
.free   lda land                ; what slid here has been drawn in by now
        beq .state
        jsr Mark
.state  ldx state
        lda PlayHi,x
        pha
        lda PlayLo,x
        pha
        rts
PlayLo  .byte <(Clean-1), <(Title-1), <(FarSand-1), <(Sand-1), <(Run-1), <(Judged-1), <(FarRead-1), <(FarRead-1), <(End-1)
PlayHi  .byte >(Clean-1), >(Title-1), >(FarSand-1), >(Sand-1), >(Run-1), >(Judged-1), >(FarRead-1), >(FarRead-1), >(End-1)

; Fresh: carry set if fire was pressed since the last time anybody asked.
Fresh   asl tap                 ; and that leaves it 0
        rts

        SUBROUTINE
Clean   ldx clock               ; 1 to 16 the RAM, the picture's and the words' in turn; 17 to 19 the forks
        cpx #17
        bcs .fork
        dex
        txa
        lsr
        ldx #RAM_PIC
        bcs .words
        ldx #RAM_SHIELD
.words  jmp ShWipe
.fork   lda next
        cmp #S_POKE
        beq ToPoke
        cmp #S_READ
        beq ToRead
        cmp #S_ALL
        beq ToRead
        cpx #20
        bcs .next
        lda Times6-17,x
        tay
        ldx #0
.six    lda Forks,y
        sta line6,x
        iny
        inx
        cpx #6
        bne .six
        ldx clock
        ldy ForkAt-17,x
        ldx #2
        jmp RowOut
.next   cmp #S_TITLE
        beq ToTitle
        cmp #S_END
        beq ToEnd
        cmp #S_JUDGE            ; back from the reading
        bne .sand
        jsr AllRows
        jmp ToJudge
.sand
        ldx #SAY_SAND
        jsr Tell
        lda #S_SAND
        jsr Go
        ldx #0
        beq Sums                ; always
Times6  .byte 0, 6, 12

ToEnd   jsr AllRows
        lda #0
        sta who                 ; which of the four
        lda #S_END
        jsr Go
; falls through
EndSay  lda who
        clc
        adc #SAY_SEND
        tax
        jmp Tell

ToRead  tax                     ; state A
        lda #1
        cpx #S_READ
        beq .one
        lda #$40
.one    sta view
        lda #$80                ; a page is to begin
        sta goesy+1
        txa
        jmp Go

ToPoke  ldx #SAY_ASK
        jsr Tell
        lda #0
        sta paused
        ldx #3
.none   sta figs,x
        dex
        bpl .none
        lda #$FF                ; the row before the first is over
        sta row
        sta goesx+3
        lda #S_POKE
        jmp Go

ToTitle ldx #SAY_TITLE
        jsr Tell
        lda #S_TITLE
        jsr Go
; falls through
; Chart: any four figures, and all that comes of them, all on the screen.
        SUBROUTINE
Chart   ldx #3
.any    lda rnd,x
        and #$0F
        sta figs,x
        dex
        bpl .any
        ldx #$F0
; falls through
; Sums: the other eleven figures, from the first four. X is $F0 to have it all on the screen, 0 for none.
        SUBROUTINE
Sums    stx third
        ldy #0                  ; Daughter Y: row Y of each Mother in turn, down the page
.girl   ldx #0
        stx keep
.mother lda figs,x
        and RowBit,y
        cmp #1                  ; carry is set if it is not 0
        rol keep
        inx
        cpx #MOTHERS
        bne .mother
        lda keep
        sta figs+MOTHERS,y
        iny
        cpy #4
        bne .girl
        ldx #0                  ; one dot and one is two, one and two is odd: exclusive or
        ldy #0
.child  lda figs,x
        eor figs+1,x
        sta figs+CHILD,y
        inx
        inx
        iny
        cpy #JUDGE-CHILD+1
        bne .child
        ldx #JUDGE
.see    lda figs,x
        ora third
        sta figs,x
        dex
        bpl .see
        lda #0
        sta who
        sta row
; falls through
AllRows lda #0
        sta qat
        lda #16
        sta qn
        rts

        SUBROUTINE
Title   jsr Fresh
        bcs Begin
        lda clock               ; another, for somebody walking past
        cmp #240
        bcc .r
        lda #0
        sta clock
        jmp Chart
.r      rts

        SUBROUTINE
Begin   jsr Hide
        lda #S_POKE
        jmp Wipe

        SUBROUTINE
Sand    lda clock
        cmp #8
        bcc .r
        lda #0
        sta clock
        lda row
        cmp #4
        beq .next
        ldx who
        jsr Uncover
        inc row
.r      rts
.next   lda #0
        sta row
        inc who
        lda who
        cmp #MOTHERS
        bne .r
        lda #0
        sta step
        jsr Stack
        lda #S_RUN
        jmp Go

; Uncover: row `row` of figure X is on the screen from now on, with a sound that says odd or even.
        SUBROUTINE
Uncover ldy row
        lda figs,x
        ora SeenBit,y
        sta figs,x
        and RowBit,y
        cmp #1                  ; carry if it is one dot
        ldy #19
        bcc .even
        ldy #12
.even   txa
        pha
        lda #8
        ldx #4
        jsr Noise
        pla
        tax
; falls through
; Again: draw row `row` of figure X's level again.
Again   lda Level,x
        asl
        asl
        adc row
        sta qat
        lda #1
        sta qn
        rts

; Cover: and off it again.
Cover   ldy row
        lda SeenBit,y
        eor #$FF
        and figs,x
        sta figs,x
        jmp Again

HOLD    = 12                    ; frames the two rows lie together before they are one. An even number
PAUSE   = 60                    ; frames to read the words before anything moves

; Run: the 36 steps. `paused` is 0 to go on, $80 to stay, and $40 to stay after this step.
        SUBROUTINE
Run     lda joy
        and #$C0
        bne .stick
        sta held
        jsr Fresh
        bcs .fire
        bit paused
        bmi .r
        lda moving
        beq .send
        jmp Slide
.send   lda clock
        cmp #PAUSE
        bcc .r
        jmp Send
.r      rts

.fire   lda paused
        bne .goon
        lda #$80
        sta paused
        ldx #SAY_PAUSE
        jmp Tell
.goon   lda #0
        sta paused
        lda moving
        bne .words
        jsr Hide
.words  lda step
        cmp #TURNS
        bcc Stack
        ldx #SAY_ADD
        jmp Tell

; Stack: the words for the Daughter that step A belongs to.
Stack   lsr
        clc
        adc #SAY_STACK
        tax
        jmp Tell

.stick  ldx held                ; a push is one step. Held, it goes quickly
        inc held
        cpx #0
        beq .push
        cpx #24
        bcc .r
        lda #18
        sta held
.push   lda #$80
        sta paused
        bit joy
        bpl Back
        lda moving              ; to the right: what is on its way arrives
        bne .land
        lda step
        cmp #STEPS
        bcs .judge
        cpx #0                  ; held: there at once
        bne .land
        lsr paused              ; $40
        jmp Send
.land   jmp Land
.judge  jmp ToJudge

; Back: the last step is taken away, or the one that is half done.
        SUBROUTINE
Back    lda moving
        bne .shown
        lda step
        beq .shown
        dec step
        lda step
        jsr At
        ldx who
        bcs .one
        inx
        inx
        inx
        inx
        jsr Cover
        inc row
        jsr Cover
        dec qat
        inc qn
        bne .shown              ; always
.one    jsr Cover
.shown  lda #0
        sta moving
        inc land                ; the marks for the step before, when this is drawn
        jmp Explain

; Land: the step is done.
        SUBROUTINE
Land    lda step
        jsr At
        ldx who
        bcs .one
        inx
        inx
        inx
        inx
        jsr Uncover
        inc row
        jsr Uncover
        dec qat
        inc qn
        bne .shown              ; always
.one    jsr Uncover
.shown  lda #0
        sta moving
        inc land
        inc step
        lda paused
        beq .run
        lda #$80
        sta paused
        bne Explain             ; always
.run    lda step
        cmp #STEPS
        bne .not
        jmp ToJudge
.not    cmp #TURNS
        bcs .add
        lsr                     ; two steps to a Daughter
        bcs .r
        lda step
        jmp Stack
.add    bne .r
        lda #0
        sta clock
        ldx #SAY_ADD
        jmp Tell
.r      rts

; Explain: the sum that was the last step, in words.
        SUBROUTINE
Explain lda step
        beq .stack
        sec
        sbc #1
        cmp #TURNS
        bcc .stack
        jsr At
        jsr Parent
        ldy row
        lda figs+1,x            ; the one on the left is said first
        and RowBit,y
        cmp #1
        lda #0
        rol
        sta keep
        lda figs,x
        and RowBit,y
        cmp #1
        rol keep
        lda #SAY_22
        adc keep
        tax
        jmp Tell
.stack  jmp Stack

; At: step A is row `row` of figure `who`. Carry is clear if it is a Daughter: then `who` is
; 0 to 3, and it is two rows, `row` and the next.
        SUBROUTINE
At      cmp #TURNS
        bcs .add
        lsr
        sta who
        lda #0
        rol
        asl
        sta row
        rts
.add    sbc #TURNS
        pha
        and #3
        sta row
        pla
        lsr
        lsr
        clc
        adc #CHILD
        sta who
        sec
        rts

; Parent: X is the first of the two figures that make figure `who`.
Parent  lda who
        asl
        sec
        sbc #2*CHILD
        tax
        rts

; Place: the sprites on the two rows that step A is made from.
        SUBROUTINE
Place   jsr At
        ldx #0
.both   stx third
        lda who
        cmp #CHILD
        bcs .add
        sta t0                  ; Mother row+X, her row `who`
        txa
        adc row
        tax
        bpl .got                ; always
.add    lda row
        sta t0
        jsr Parent
        txa
        clc
        adc third
        tax
.got    ldy t0
        lda figs,x
        jsr Dots
        lda Level,x
        jsr High
        ldy Middle,x
        jsr From
        ldx third
        inx
        cpx #2
        bne .both
        rts

; Mark: what slid is gone. If the chart is paused, white dots show what the last step was made from.
        SUBROUTINE
Mark    lda paused
        beq .hide
        lda step
        beq .hide
        sec
        sbc #1
        jsr Place
        lda #0
        sta land
        jmp FlyOut
.hide   jmp Hide

; Send: begin a step.
        SUBROUTINE
Send    lda step
        cmp #STEPS
        bne .go
        jmp ToJudge
.go     jsr Place
        ldx #0
.both   stx third
        lda who
        cmp #CHILD
        bcs .add
        txa
        adc row
        sta t0
        lda who
        adc #MOTHERS
        tax
        bne .got                ; always
.add    tax
        lda row
        sta t0
.got    lda Level,x
        jsr High
        ldy Middle,x
        ldx third
        jsr To
        inx
        cpx #2
        bne .both
        jsr Slow
        lda #32+HOLD
        bcc .slow
        lda #16+HOLD
.slow   sta moving
        rts

; Slow: carry clear if this step is one to be followed: the first Daughter, or the first sum.
Slow    lda step
        cmp #2
        bcc .r
        sbc #TURNS
        cmp #4
.r      rts

; High: the lowest line of row t0 on level A.
High    asl
        asl
        adc t0
        tay
        lda Bottom,y
        rts

; Dots: sprite `third` looks like row Y of figure A.
        SUBROUTINE
Dots    and RowBit,y
        cmp #1
        lda #%11001100          ; two dots
        bcc .two
        lda #%00110000          ; one
.two    ldy third
        sta shape,y
        rts

; From: sprite `third` starts at line A, over square Y. X is kept.
From    sty keep
        ldy third
        sta flyy+2,y
        lda keep
        asl
        asl
        sec
        sbc #5                  ; a square to the left, and a wide sprite is a dot late
        sta flyx+2,y
        lda #$80
        sta flyx,y
        sta flyy,y
        rts

; To: sprite X goes to line A, over square Y. Works out what to add each frame of 16. X is kept.
        SUBROUTINE
To      sec
        sbc flyy+2,x
        sta goesy,x
        lda #0
        sbc #0
        sta goesy+2,x
        tya
        asl
        asl
        sec
        sbc #5
        sec
        sbc flyx+2,x
        sta goesx,x
        lda #0
        sbc #0
        sta goesx+2,x
        ldy #4                  ; times 256, over 16
.twice  asl goesx,x
        rol goesx+2,x
        asl goesy,x
        rol goesy+2,x
        dey
        bne .twice
        rts

; Slide: a frame of it. A slow one moves every other frame.
        SUBROUTINE
Slide   lda moving
        cmp #HOLD+1
        bcc .still
        jsr Slow
        bcs .on
        lda moving
        lsr
        bcs .still
.on     jsr .step
        jsr FlyOut
.still  dec moving
        bne .r
        jmp Land
.r      rts
.step   ldx #1
.each   lda flyx,x
        clc
        adc goesx,x
        sta flyx,x
        lda flyx+2,x
        adc goesx+2,x
        sta flyx+2,x
        lda flyy,x
        clc
        adc goesy,x
        sta flyy,x
        lda flyy+2,x
        adc goesy+2,x
        sta flyy+2,x
        dex
        bpl .each
        rts

ToJudge lda #0
        sta paused
        lda #1                  ; the white dots go, if there are any
        sta land
        lda figs+JUDGE
        and #$0F
        tay
        ldx JudgeSay,y
        jsr Tell
        lda #12
        ldx #12
        ldy #20
        jsr Noise
        lda #S_JUDGE
        jmp Go

; End: left and right through the four, and fire.
        SUBROUTINE
End     jsr Fresh
        bcs .go
        lda joyNew
        and #$C0
        beq .r
        asl
        lda who
        bcc .left
        adc #0                  ; one more, which is the carry
        bcc .put                ; always
.left   adc #3
.put    and #3
        sta who
        lda #5
        ldx #12
        ldy #20
        jsr Noise
        jmp EndSay
.go     ldx who
        beq .phone
        dex
        beq Reading
        dex
        beq .sums
        lda #S_POKE
        jmp Wipe
.phone  lda #ROOM_QR
        sta nextroom
.r      rts
.sums   lda #S_RUN              ; the whole chart, stopped after its last step
        jsr Go
        lda #$80
        sta paused
        inc land
        jmp Explain

Reading lda #0
        sta goesy               ; read from the first place
        sta goesx               ; which is no sum
        lda #S_READ
        jmp Wipe

        SUBROUTINE
Judged  jsr Fresh
        bcc .stay
        jmp Reading
.stay   lda joy                 ; back into the sums, to look
        asl
        bpl .no
        lda held
        bne .same
        inc held
        lda #S_RUN
        jsr Go
        lda #$80
        sta paused
        jmp Back
.no     lda #0
        sta held
.same   rts

; Hide: no dots are sliding.
        SUBROUTINE
Hide    lda #0
        sta moving
        sta land
        sta shape
        sta shape+1
        lda shown
        bmi .r
        jsr FlyOut
.r      lda #0                  ; Begin uses it
        rts

; DrawRow: row X of the screen, 0 to 15, from what is known of its figures.
        SUBROUTINE
DrawRow lda #0
        ldy #5
.none   sta line6,y
        dey
        bpl .none
        stx keep
        txa
        and #3
        tay
        lda SeenBit,y
        ora RowBit,y
        sta t0
        lda RowBit,y
        sta third
        txa
        lsr
        lsr
        tay
        ldx LastOf,y
        lda FirstOf,y
        sta tlen
.each   lda figs,x
        and t0
        cmp #$10
        bcc .next               ; it is not there yet
        and third
        bne .one
        ldy Middle,x
        dey
        jsr .dot
        iny
        iny
        jsr .dot
        jmp .next
.one    ldy Middle,x
        jsr .dot
.next   cpx tlen
        beq .out
        dex
        bpl .each               ; always
.out    ldx keep
        ldy Bottom,x
        ldx #DOT
        jmp RowOut
.dot    sty tcol                ; light square Y. X and Y are kept
        stx trow
        lda SqBit,y
        ldx SqByte,y
        ora line6,x
        sta line6,x
        ldx trow
        ldy tcol
        rts
FirstOf .byte 0, 8, 12, 14
LastOf  .byte 7, 11, 13, 14
RowBit  .byte 8, 4, 2, 1
SeenBit .byte $80, $40, $20, $10

        SUBROUTINE
Stir    ldy #11                 ; eleven steps of a 32-bit shift register, ARCANON's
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
