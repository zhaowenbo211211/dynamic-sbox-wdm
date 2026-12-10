function genList = sboxGenList()
% Legacy sbox_gen_list: the 128 integers in 1..255 coprime with 256.
genList = zeros(1, 128);
p = 0;
for i = 1:255
    if gcd(i, 256) == 1
        p = p + 1;
        genList(p) = i;
    end
end
end
