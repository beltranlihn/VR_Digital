float fog = FogP.z * (1.0 - exp(-max(Dist - FogP.x, 0.0) / max(FogP.y, 1.0))) * exp(-abs(WP.z) / max(FogP.w, 1.0));
col = lerp(col, FogCol, fog);
[branch] if (Ms < 0.0)
{
  float f1 = 1.0 - saturate(V.z);
  float f2 = f1 * f1;
  float refl = WaterP.x + (1.0 - WaterP.x) * f2 * f2 * f1;
  col = lerp(WaterBody, col, refl * WaterP.y);
}
return col + dith;
