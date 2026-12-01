// MotePS: fs_mote de shaders.js (puntos suaves). Entradas: UV0 (esquina), Fade (alpha, k), cMote, cMote2. Opacity en Alpha.
float s = smoothstep(1.0, 0.0, length(UV0.xy));
s *= s;
Alpha = saturate(Fade.x * s);
return lerp(cMote.rgb, cMote2.rgb, Fade.y);
