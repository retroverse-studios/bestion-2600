; The kit's table of rooms: the title, the birthday and its reading, how it works, and the QR code.
RoomSlice  .byte SL_MENU, SL_DATES, SL_HOW, SL_QR
RoomInitLo  .byte <(TiInit-1), <(BeInit-1), <(HowInit-1), <(QrInit-1)
RoomInitHi  .byte >(TiInit-1), >(BeInit-1), >(HowInit-1), >(QrInit-1)
RoomWorkLo  .byte <(TiWork-1), <(BeWork-1), <(HowWork-1), <(QrWork-1)
RoomWorkHi  .byte >(TiWork-1), >(BeWork-1), >(HowWork-1), >(QrWork-1)
RoomKernLo  .byte <(TiKernel-1), <(NuKernel-1), <(HowKernel-1), <(QrKernel-1)
RoomKernHi  .byte >(TiKernel-1), >(NuKernel-1), >(HowKernel-1), >(QrKernel-1)
