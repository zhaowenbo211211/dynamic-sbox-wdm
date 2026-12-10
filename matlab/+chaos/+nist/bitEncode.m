function bits = bitEncode(values, bitsPerValue)
% Encode integer values into a flat bit vector, LSB-first per value,
% matching the legacy convert_10bits_to_asic bit order (extract bit 0, then
% shift right, repeating). Values are emitted one after another.
%
% values:       vector of nonnegative integers.
% bitsPerValue: number of low-order bits to emit per value (1..52).
% Returns a 1xN double row vector of 0/1.
if ~isvector(values) || any(values(:) < 0) || any(mod(values(:), 1) ~= 0)
    error('chaos:nist:Value', 'values must be a vector of nonnegative integers.');
end
if ~isscalar(bitsPerValue) || mod(bitsPerValue, 1) ~= 0 ...
        || bitsPerValue < 1 || bitsPerValue > 52
    error('chaos:nist:BitWidth', 'bitsPerValue must be an integer in 1..52.');
end
values = values(:);
chars = dec2bin(values, bitsPerValue);   % N x bitsPerValue, MSB-first
chars = fliplr(chars);                    % LSB-first
nums = chars - '0';
bits = reshape(nums.', 1, []);
end
