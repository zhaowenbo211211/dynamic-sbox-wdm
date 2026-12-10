function h = sha256file(path)
% SHA-256 hex digest of a file's raw bytes.
if ~isfile(path)
    error('chaos:io:NoFile', 'File not found: %s', path);
end
fid = fopen(path, 'r');
if fid < 0
    error('chaos:io:ReadFail', 'Cannot open: %s', path);
end
cleanup = onCleanup(@() fclose(fid)); %#ok<NASGU>
bytes = fread(fid, Inf, '*uint8');
h = chaos.io.sha256bytes(bytes);
end
