class NB:
    def __init__(self, mat):
        self.nt = mat.node_tree
        for n in list(self.nt.nodes):
            self.nt.nodes.remove(n)

    def n(self, t, **kw):
        nd = self.nt.nodes.new(t)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def L(self, a, b):
        self.nt.links.new(a, b)

    def sock(self, x, node, i):
        if isinstance(x, (int, float)):
            node.inputs[i].default_value = float(x)
        else:
            self.L(x, node.inputs[i])

    def m(self, op, a, b=0.0, clamp=False):
        nd = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.sock(a, nd, 0); self.sock(b, nd, 1)
        return nd.outputs[0]

    def ss(self, e0, e1, x):          # smoothstep(e0, e1, x)
        nd = self.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', clamp=True)
        self.sock(x, nd, 0); nd.inputs[1].default_value = e0; nd.inputs[2].default_value = e1
        nd.inputs[3].default_value = 0.0; nd.inputs[4].default_value = 1.0
        return nd.outputs[0]

    def band(self, x, w, aa=0.03):    # 1 where |x| < w (soft by aa)
        return self.m('SUBTRACT', 1.0, self.ss(w - aa, w + aa, self.m('ABSOLUTE', x)))

    def rgb(self, c):
        nd = self.n('ShaderNodeRGB'); nd.outputs[0].default_value = (*c, 1.0)
        return nd.outputs[0]

    def mix(self, a, b, f):
        nd = self.n('ShaderNodeMix', data_type='RGBA', clamp_factor=True)
        self.sock(f, nd, 0)
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple):
                nd.inputs[i].default_value = (*x, 1.0)
            else:
                self.L(x, nd.inputs[i])
        return nd.outputs[2]

    def cmul(self, a, b):
        nd = self.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY', clamp_factor=True)
        nd.inputs[0].default_value = 1.0
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple):
                nd.inputs[i].default_value = (*x, 1.0)
            elif isinstance(x, float):
                nd.inputs[i].default_value = (x, x, x, 1.0)
            else:
                self.L(x, nd.inputs[i])
        return nd.outputs[2]

    def uvx(self, name):
        u = self.n('ShaderNodeUVMap'); u.uv_map = name
        s = self.n('ShaderNodeSeparateXYZ'); self.L(u.outputs[0], s.inputs[0])
        return s.outputs[0], s.outputs[1]

    def val(self, name, v):
        nd = self.n('ShaderNodeValue'); nd.name = name; nd.outputs[0].default_value = v
        return nd.outputs[0]


