// MB_BlobMesh.hlsl - BORRADOR de la traduccion directa de mb_mesh.py / mb_field.py a Custom nodes de Unreal.
// NO esta en ningun asset. Mismos nombres y misma cuenta que el prototipo (lo validado offline es esto).
//
// Malla: 6 icoesferas unitarias (nivel 5: 10.242 vertices c/u) en UN static mesh; el indice de gota va en UV1.x
// (o vertex color R = j/8). Material OPACO, Unlit, con MSAA. Bounds del componente agrandados (BoundsScale) porque
// el WPO mueve los vertices hasta ~110 u.
// P[j], R[j] (6 float4 = xyz centro local, w radio) los calcula el material igual que hoy (primer bucle del Custom_0,
// con BreathMap de Custom_1..4) o el BP por cuadro. Smth = Smoothness, Iso = Rad*0.02 (el eps del march).

// ---------------------------------------------------------------- comun (VS y PS)
float BlobField(float3 p, float4 B[6], float k)
{
    float res = 100000.0;
    for (int j = 0; j < 6; j++)
    {
        float ds = length(p - B[j].xyz) - B[j].w;
        float h = saturate(0.5 + 0.5 * (res - ds) / k);
        res = lerp(res, ds, h) - k * h * (1.0 - h);
    }
    return res;
}

float4 BlobFieldGrad(float3 p, float4 B[6], float k)   // xyz = grad, w = F
{
    float res = 100000.0; float3 g = 0;
    for (int j = 0; j < 6; j++)
    {
        float3 v = p - B[j].xyz; float ln = length(v) + 1e-6;
        float ds = ln - B[j].w;
        float h = saturate(0.5 + 0.5 * (res - ds) / k);
        res = lerp(res, ds, h) - k * h * (1.0 - h);
        g = lerp(g, v / ln, h);            // |grad| <= 1
    }
    return float4(g, res);
}

float CellGap(float3 p, float4 B[6], int j)            // <= 0: el punto es de la gota j
{
    float dj = length(p - B[j].xyz) - B[j].w; float mo = 100000.0;
    for (int i = 0; i < 6; i++) if (i != j) mo = min(mo, length(p - B[i].xyz) - B[i].w);
    return dj - mo;
}

// ---------------------------------------------------------------- VS (Custom en World Position Offset, en espacio local)
// d = posicion local del vertice de la icoesfera unitaria. Devuelve la posicion local final.
float3 MB_ProjectVertex(int j, float3 d, float4 B[6], float k, float Iso)
{
    float3 c = B[j].xyz; float s = 0.0; float tol = 0.01 * B[j].w;
    for (int i = 0; i < 12; i++)                    // trazado desde adentro: s += -F (no cruza nunca la superficie). Medido: 10 alcanza (superficie propia a < 0,17 u)
    {
        float f = BlobField(c + d * s, B, k) - Iso;
        if (f > -tol) break;
        s += -f;
    }
    for (int n = 0; n < 2; n++)                     // Newton con la derivada analitica
    {
        float4 gf = BlobFieldGrad(c + d * s, B, k);
        float st = -(gf.w - Iso) / max(dot(gf.xyz, d), 0.1);
        s = max(s + clamp(st, -4.0 * tol, 4.0 * tol), 0.0);   // paso acotado (rayos rasantes)
    }
    if (CellGap(c + d * s, B, j) > 0.0)             // ya no es de esta gota: recortar a la frontera de su celda
    {
        float lo = 0.0, hi = s;
        for (int b = 0; b < 10; b++) { float m = 0.5 * (lo + hi); if (CellGap(c + d * m, B, j) > 0.0) hi = m; else lo = m; }
        s = lo;                                     // queda ADENTRO del cuerpo: lo tapa el z-buffer, la vecina pinta su lado
    }
    return c + d * s;
}
// WPO = TransformLocalVectorToWorld(MB_ProjectVertex(...) * escala - LocalPosition)

// ---------------------------------------------------------------- PS (normal analitica; sin clip ni discard)
float3 MB_Normal(float3 pLocal, float4 B[6], float k)
{
    return normalize(BlobFieldGrad(pLocal, B, k).xyz);
}
// Color = lerp(ColorShadow, ColorLight, saturate(dot(nrm, L)*0.5+0.5)) * Brightness, + el giro de GradPhase y el campo
// de flujo de hoy, copiados tal cual del Custom_0 (operan sobre nrm y la posicion local: no cambian).
