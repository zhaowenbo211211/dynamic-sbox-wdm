classdef LegacyBitMixer
    % Bit-array reference implementation: [z LSB-first, y, x], old i -> i+k.
    methods (Static)
        function xyz = apply(xyz,bits,k)
            validateattributes(bits,{'double'},{'scalar','integer','>=',2,'<=',32});
            validateattributes(xyz,{'double'},{'size',[1 3],'real','finite','>=',0,'<',1});
            validateattributes(k,{'double'},{'scalar','integer','>=',1,'<=',3*bits});
            words=floor(xyz*2^bits);
            a=zeros(1,3*bits);
            for j=1:3
                a((j-1)*bits+(1:bits))=bitget(words(4-j),1:bits);
            end
            a=circshift(a,[0 k]);
            for j=1:3
                value=0;
                for i=bits:-1:1
                    value=a((j-1)*bits+i)*2^(-(bits-i+1))+value;
                end
                xyz(4-j)=value;
            end
        end
    end
end
