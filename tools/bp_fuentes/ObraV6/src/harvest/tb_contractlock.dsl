(fn ContractLock ()
  (if (and (|GetbStageLock) (|GetbReady))
    (Input|DisableInput self (Game|GetPlayerController 0))))
