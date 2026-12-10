classdef LegacyStepGenerator
    % Value object: all formerly persistent state is explicit and copyable.
    properties (SetAccess = private)
        Bits
        Prime
        Primary
        Secondary
        OriginPrimary
        OriginSecondary
    end
    methods
        function obj = LegacyStepGenerator(bits)
            validateattributes(bits, {'double'}, {'scalar','integer','>=',2,'<=',32});
            obj.Bits=bits;
            p=2^bits-1;
            while ~isprime(p), p=p-2; end
            obj.Prime=p;
            obj.Primary=[5 1 10]; obj.Secondary=[5 5 10];
            obj.OriginPrimary=obj.Primary; obj.OriginSecondary=obj.Secondary;
            % Legacy initialization consumes one recurrence and discards it.
            [obj,~]=obj.next();
        end
        function [obj,k] = next(obj)
            a=obj.Primary; b=obj.Secondary; p=obj.Prime;
            temp=mod(2*a(1)*a(3)-a(2),p);
            a(2)=a(3); a(3)=temp;
            k=mod(temp,3*obj.Bits);
            if k==0, k=1; end
            if a(2)==obj.OriginPrimary(2) && a(3)==obj.OriginPrimary(3)
                temp1=mod(2*b(1)*b(3)-b(2),p);
                b(2)=b(3); b(3)=temp1;
                a(1)=mod(a(1)+1+k+temp1,p);
                if a(1)==0, a(1)=1; end
                a(3)=mod(2*a(1),p);
                obj.OriginPrimary(1)=a(1); obj.OriginPrimary(3)=a(3);
                if b(2)==obj.OriginSecondary(2) && b(3)==obj.OriginSecondary(3)
                    b(1)=mod(b(1)+1+a(3),p);
                    b(3)=mod(2*b(1)*b(3)-b(2),p);
                    obj.OriginSecondary(1)=b(1); obj.OriginSecondary(3)=b(3);
                end
            end
            obj.Primary=a; obj.Secondary=b;
        end
        function s = snapshot(obj)
            s=struct('schema','legacy-step-v1','bits',obj.Bits,'prime',obj.Prime, ...
                'primary',obj.Primary,'secondary',obj.Secondary, ...
                'originPrimary',obj.OriginPrimary,'originSecondary',obj.OriginSecondary);
        end
    end
    methods (Static)
        function obj = fromSnapshot(s)
            if ~isstruct(s) || ~isfield(s,'schema') || ~strcmp(s.schema,'legacy-step-v1')
                error('chaos:CheckpointVersion','Unsupported step-generator checkpoint.');
            end
            obj=chaos.core.LegacyStepGenerator(s.bits);
            if s.prime~=obj.Prime, error('chaos:CheckpointState','Wrong modulus.'); end
            names={'primary','secondary','originPrimary','originSecondary'};
            for j=1:numel(names)
                validateattributes(s.(names{j}),{'double'},{'size',[1 3],'finite','real','integer','nonnegative'});
            end
            obj.Primary=s.primary; obj.Secondary=s.secondary;
            obj.OriginPrimary=s.originPrimary; obj.OriginSecondary=s.originSecondary;
        end
    end
end
