function d = diffTableMax(sbox)
% Legacy my_diff_table: maximum entry of the DDT over a permutation of
% 0..L-1 (L a power of two). D(a,b) = #{x : sbox(x xor a) xor sbox(x) = b}.
% Shared math function used by construction screening and standalone
% differential-uniformity evaluation.
validateattributes(sbox, {'double'}, {'vector','integer','nonnegative','finite'});
L = numel(sbox);
if L < 2 || L ~= 2^round(log2(L))
    error('chaos:sbox:Length', 'sbox length must be a power of two >= 2.');
end
if ~isequal(sort(sbox(:).'), 0:L-1)
    error('chaos:sbox:Permutation', 'sbox must be a permutation of 0..%d.', L-1);
end
D = zeros(L-1, L);
for a = 1:L-1
    for x = 0:L-1
        b = bitxor(sbox(bitxor(x, a) + 1), sbox(x + 1));
        D(a, b + 1) = D(a, b + 1) + 1;
    end
end
d = max(D(:));
end
