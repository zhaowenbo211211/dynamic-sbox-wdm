function h = sha256bytes(bytes)
% SHA-256 hex digest of the raw bytes using the bundled JVM.
% uint8 is converted to Java byte via typecast (bit reinterpretation), NOT
% via int8() which saturates values 128..255 to 127.
if isempty(bytes)
    h = 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855';
    return;
end
validateattributes(bytes, {'uint8','int8'}, {'vector'});
if isa(bytes, 'uint8')
    bytes = typecast(bytes(:), 'int8');
end
bytes = bytes(:);
md = java.security.MessageDigest.getInstance('SHA-256');
digest = md.digest(bytes);
h = sprintf('%02x', typecast(digest, 'uint8'));
end
