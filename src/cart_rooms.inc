; The kit's table of rooms: the game, and the QR code.
RoomSlice  .byte SL_MENU, SL_QR
RoomInitLo .byte <(GaInit-1), <(QrInit-1)
RoomInitHi .byte >(GaInit-1), >(QrInit-1)
RoomWorkLo .byte <(GaWork-1), <(QrWork-1)
RoomWorkHi .byte >(GaWork-1), >(QrWork-1)
RoomKernLo .byte <(ShKernel-1), <(QrKernel-1)
RoomKernHi .byte >(ShKernel-1), >(QrKernel-1)
