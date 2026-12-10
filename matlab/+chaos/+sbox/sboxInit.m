function [s, gen] = sboxInit(first)
% Legacy sbox_init: round gen = first up to a value coprime with 256, then
% build the affine cycle s(i) = first + (i-1)*gen (mod 256).
validateattributes(first, {'double'}, {'scalar','integer','>=',0,'<=',255,'finite'});
gen = first;
while gcd(gen, 256) ~= 1
    gen = mod(gen + 1, 256);
    if gen == 0
        gen = 1;
    end
end
now = first;
s = zeros(1, 256);
for i = 1:256
    s(i) = now;
    now = mod(now + gen, 256);
end
end
