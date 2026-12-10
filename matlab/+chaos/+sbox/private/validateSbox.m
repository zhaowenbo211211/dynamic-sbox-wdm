function [L, n] = validateSbox(sbox)
% Validate that sbox is a permutation of 0..L-1 with L a power of two.
% Returns L and n = log2(L). Shared by the metric functions.
validateattributes(sbox, {'double'}, {'vector','integer','nonnegative','finite'});
L = numel(sbox);
if L < 2 || L ~= 2^round(log2(L))
    error('chaos:sbox:Length', 'sbox length must be a power of two >= 2.');
end
n = round(log2(L));
if ~isequal(sort(sbox(:).'), 0:L-1)
    error('chaos:sbox:Permutation', 'sbox must be a permutation of 0..%d.', L-1);
end
end
