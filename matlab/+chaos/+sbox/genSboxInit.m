function [sbox, point] = genSboxInit(stream, point, sInit)
% Legacy gen_sbox_init_8bit: draw a permutation from sInit by deleting the
% picked candidate each step. Consumes exactly 256 stream words.
validateattributes(stream, {'double'}, {'vector','integer','nonnegative','finite'});
validateattributes(point, {'double'}, {'scalar','integer','positive','finite'});
validateattributes(sInit, {'double'}, {'vector','numel',256,'integer','nonnegative','finite'});
countS = 256;
sbox = zeros(1, 256);
pool = sInit;
for i = 1:256
    pick = mod(stream(point), countS) + 1;   % 1..countS
    sbox(i) = pool(pick);
    if pick < countS
        pool(pick:countS-1) = pool(pick+1:countS);   % left-shift delete
    end
    countS = countS - 1;
    point = point + 1;
end
end
