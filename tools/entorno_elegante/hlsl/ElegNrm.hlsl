// ElegNrm (E4): la normal horneada en UV5 (x, y en ejes locales de Unreal; z > 0 siempre: terreno visto desde arriba)
return float3(NUV.x, NUV.y, sqrt(saturate(1.0 - dot(NUV, NUV))));
