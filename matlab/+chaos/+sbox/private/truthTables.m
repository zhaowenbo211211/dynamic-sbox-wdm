function bits = truthTables(sbox)
% Truth tables of all coordinate Boolean functions of an n-bit S-box.
% Returns an L x n 0/1 matrix; column j is bit (n-j) of S(x) (MSB-first
% ordering from dec2bin). Coordinate labeling is arbitrary but consistent
% across all metric functions, so pairwise/SAC semantics are unaffected.
sbox = sbox(:);
L = numel(sbox);
n = round(log2(L));
bits = dec2bin(sbox, n) - '0';
end
