(fn ObraSayLater (Clip Delay)
  (Variables|Interno|SetPendingVO Clip)
  (Variables|Interno|SetVODur (Components|GeometryCache|GetDuration Clip))
  (Utilities|Time|SetTimerbyFunctionName self "SayPendingNow" Delay))
