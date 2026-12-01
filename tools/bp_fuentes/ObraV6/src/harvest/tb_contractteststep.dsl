(fn ContractTestStep ()
  (if (and (|GetbContractTest) (and (|GetbContractBegan) (and (not (|GetbOutroCalled)) (or (|GetbStageDone) (> (- (Utilities|Time|GetGameTimeInSeconds) (Variables|Z-Contrato|GetContractT0)) (Variables|11CONTRATO|GetContractFirewall))))))
    (Class|BPBreathStageSC|StageOutro self)))
