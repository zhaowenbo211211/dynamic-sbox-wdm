classdef FloorQuantizer
    % Double arithmetic followed by floor quantization; no integer emulation.
    properties (SetAccess = private)
        Bits
    end
    methods
        function obj = FloorQuantizer(bits)
            validateattributes(bits, {'double'}, {'scalar','integer','>=',1,'<=',64});
            obj.Bits = bits;
        end
        function y = apply(obj, x)
            validateattributes(x, {'double'}, {'real','finite'});
            y = floor(x .* 2^obj.Bits) ./ 2^obj.Bits;
        end
    end
end
