(fn HangInitIf ()
  (if (not (|GetbHangReady))
    (CallFunction|HangInit)))
