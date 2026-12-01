// AlmaWPO: offset local (uu) que va a Transform Vector Local->World -> World Position Offset
AlmaF F;
float R = length(LP);
float3 p = F.W(LP / max(R, 0.001));
float3 V = F.W(Vdir.xyz);
float2 s = F.shapeAt(p, Shape, ShapeB, VA, VA2, DynA, Audio, V, RipO0, RipO1, RipO2, RipO3, RipO4, RipO5, RipO6, RipO7, RipA0, RipA1, true);
float3 q = F.place(p, s.x, DynA.w, F.W(Stretch.xyz), Stretch.w, F.W(Lag.xyz), Lag.w);
return F.U(q) * R - LP;
