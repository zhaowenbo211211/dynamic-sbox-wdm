classdef HistoricalApplicationMap
    % Named historical equation, including the -x term in the z equation.
    % State is [x y z zDelay]. No quantization or application processing here.
    properties (Constant)
        Version = 'historical-application-map-v1';
    end
    properties (SetAccess = private)
        R
    end
    methods
        function obj = HistoricalApplicationMap(r)
            validateattributes(r, {'double'}, {'real','finite','scalar'});
            obj.R = r;
        end
        function out = step(obj, state)
            validateattributes(state, {'double'}, {'real','finite','size',[1 4]});
            x0=state(1); y0=state(2); z0=state(3); zn0=state(4);
            r=obj.R; k1=0.001953125; k2=0.000003814697265625; k=64;
            x=r*(x0-x0^2-r*y0)+zn0*k;
            x=mod(x,1);
            y=-y0*k2+k1*r*((2-2*x0)*y0-2*x0*z0)+k*x;
            y=mod(y,1);
            z=-z0*k2+k1*r*(2*(1-x0)*z0-2*x0*y0-x0)+k*y;
            z=mod(z,1);
            out=[x y z z0];
        end
    end
end
