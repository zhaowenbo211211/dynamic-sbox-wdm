function bu = boomerangUniformity(sbox)
% Boomerang uniformity: maximum of the Boomerang Connectivity Table over
% nonzero a,b, where BCT(a,b) = #{x : S^{-1}(S(x) xor a) xor S^{-1}(S(x xor b) xor a) = b}.
% For the AES S-box (n=8) the value is 6.
[L, ~] = validateSbox(sbox);
invS = zeros(1, L);
invS(sbox + 1) = 0:L-1;
x = 0:L-1;
bu = 0;
for a = 1:L-1
    A = invS(bitxor(sbox, a) + 1);         % S^{-1}(S(x) xor a) for all x
    for b = 1:L-1
        B = invS(bitxor(sbox(bitxor(x, b) + 1), a) + 1);
        c = sum(bitxor(A, B) == b);
        if c > bu, bu = c; end
    end
end
end
