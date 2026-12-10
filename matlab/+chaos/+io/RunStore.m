classdef RunStore
    % Run management: non-conflicting IDs, config record, source content
    % hashes, artifact index with SHA-256, atomic writes, run status,
    % checkpoints and resume, and config-driven required-artifact checks.
    % No implicit "latest run" lookup; callers pass explicit run ids/dirs.
    properties (SetAccess = private)
        Root
    end
    methods
        function obj = RunStore(root)
            obj.Root = root;
        end

        function run = newRun(obj, name, config, sourceFiles)
            name = char(name);
            id = obj.makeId();
            runDir = fullfile(obj.Root, name, id);
            if isfolder(runDir)
                error('chaos:io:RunExists', 'Run id already exists: %s', id);
            end
            mkdir(runDir);
            meta = struct();
            meta.schema = 'runstore-v1';
            meta.id = id;
            meta.name = name;
            meta.created = datestr(now, 'yyyy-mm-ddTHH:MM:SS');
            meta.matlabVersion = version();
            meta.matlabRelease = version('-release');
            meta.toolboxes = obj.toolboxVersions();
            meta.config = config;
            meta.configSha256 = chaos.io.sha256bytes(uint8(jsonencode(config)));
            meta.sourceManifest = obj.hashFiles(sourceFiles);
            meta.status = 'running';
            obj.writeJson(fullfile(runDir, 'run.json'), meta);

            emptyEntry = struct('relPath', {}, 'type', {}, 'bytes', {}, ...
                'sha256', {}, 'status', {});
            run = struct('id', id, 'name', name, 'dir', runDir, ...
                'meta', meta, 'manifest', struct('files', emptyEntry), ...
                'checkpoints', struct('name', {}, 'relPath', {}, 'bytes', {}, 'sha256', {}));
            obj.writeJson(fullfile(runDir, 'manifest.json'), run.manifest);
            obj.writeJson(fullfile(runDir, 'checkpoints.json'), []);
        end

        function run = addArtifact(obj, run, relPath, type)
            fullPath = fullfile(run.dir, relPath);
            if ~isfile(fullPath)
                error('chaos:io:RunStore', 'Artifact not found: %s', fullPath);
            end
            d = dir(fullPath);
            entry = struct('relPath', relPath, 'type', type, ...
                'bytes', d.bytes, 'sha256', chaos.io.sha256file(fullPath), ...
                'status', 'executed');
            run.manifest.files(end+1) = entry; %#ok<AGROW>
            obj.writeJson(fullfile(run.dir, 'manifest.json'), run.manifest);
        end

        function run = setStatus(obj, run, status)
            if ~ischar(status) || ~any(strcmp(status, ...
                    {'running','succeeded','failed','interrupted'}))
                error('chaos:io:Status', 'Unknown run status "%s".', char(status));
            end
            meta = obj.readJson(fullfile(run.dir, 'run.json'));
            meta.status = status;
            meta.updated = datestr(now, 'yyyy-mm-ddTHH:MM:SS');
            obj.writeJson(fullfile(run.dir, 'run.json'), meta);
            run.meta = meta;
        end

        function run = saveCheckpoint(obj, run, name, value)
            name = char(name);
            chkDir = fullfile(run.dir, 'checkpoints');
            if ~isfolder(chkDir), mkdir(chkDir); end
            relPath = fullfile('checkpoints', [name '.mat']);
            fullPath = fullfile(run.dir, relPath);
            chaos.io.saveAtomicMat(fullPath, 'checkpoint', value);
            d = dir(fullPath);
            entry = struct('name', name, 'relPath', relPath, ...
                'bytes', d.bytes, 'sha256', chaos.io.sha256file(fullPath));
            reg = obj.loadCheckpointRegistry(run.dir);
            idx = find(strcmp({reg.name}, name), 1);
            if isempty(idx)
                reg(end+1) = entry; %#ok<AGROW>
            else
                reg(idx) = entry;
            end
            obj.writeJson(fullfile(run.dir, 'checkpoints.json'), reg);
            meta = obj.readJson(fullfile(run.dir, 'run.json'));
            meta.latestCheckpoint = name;
            obj.writeJson(fullfile(run.dir, 'run.json'), meta);
            run.meta = meta;
            run.checkpoints = reg;
        end

        function value = loadCheckpoint(obj, run, name)
            name = char(name);
            reg = obj.loadCheckpointRegistry(run.dir);
            idx = find(strcmp({reg.name}, name), 1);
            if isempty(idx)
                error('chaos:io:CheckpointMissing', 'Checkpoint not found: %s', name);
            end
            fullPath = fullfile(run.dir, reg(idx).relPath);
            if ~isfile(fullPath)
                error('chaos:io:CheckpointMissing', 'Checkpoint file missing: %s', fullPath);
            end
            if ~strcmp(reg(idx).sha256, chaos.io.sha256file(fullPath))
                error('chaos:io:CheckpointCorrupt', 'Checkpoint hash mismatch: %s', name);
            end
            data = load(fullPath);
            if ~isfield(data, 'checkpoint')
                error('chaos:io:CheckpointCorrupt', 'Checkpoint missing variable: %s', name);
            end
            value = data.checkpoint;
        end

        function out = resumeRun(obj, runDir)
            % Resume a run: forced validation of config integrity, source-file
            % drift and the recorded checkpoint before returning any state.
            % Rejects (errors) rather than silently substituting a new config.
            run = obj.loadRun(runDir);
            meta = run.meta;
            if ~strcmp(meta.configSha256, ...
                    chaos.io.sha256bytes(uint8(jsonencode(meta.config))))
                error('chaos:io:ConfigCorrupt', 'Config hash mismatch for run %s.', run.id);
            end
            srcChecks = obj.checkFiles(meta.sourceManifest);
            if ~all([srcChecks.ok])
                error('chaos:io:SourceDrift', 'Source files drifted for run %s.', run.id);
            end
            if ~isfield(meta, 'latestCheckpoint') || isempty(meta.latestCheckpoint)
                error('chaos:io:NoCheckpoint', 'No checkpoint recorded for run %s.', run.id);
            end
            checkpoint = obj.loadCheckpoint(run, meta.latestCheckpoint);
            out = struct('run', run, 'checkpoint', checkpoint);
        end

        function run = loadRun(obj, runDir)
            meta = obj.readJson(fullfile(runDir, 'run.json'));
            if ~isfield(meta, 'schema') || ~strcmp(meta.schema, 'runstore-v1')
                error('chaos:io:RunStore', 'Unsupported run schema.');
            end
            manifest = obj.readJson(fullfile(runDir, 'manifest.json'));
            checkpoints = obj.loadCheckpointRegistry(runDir);
            run = struct('id', meta.id, 'name', meta.name, 'dir', runDir, ...
                'meta', meta, 'manifest', manifest, 'checkpoints', checkpoints);
        end

        function run = recordValidation(obj, run, report)
            chaos.io.writeAtomic(fullfile(run.dir, 'validation.json'), ...
                jsonencode(report));
            run = obj.addArtifact(run, 'validation.json', 'json');
        end

        function run = setScientificValidation(obj, run, suite)
            % Mark the run's results as scientifically validated by an
            % independent known-answer suite (e.g. TestSboxMetrics). Distinct
            % from integrity verification: validateRun proves file-level
            % hashes, this proves the underlying math was calibrated.
            meta = obj.readJson(fullfile(run.dir, 'run.json'));
            meta.scientificValidation = struct('suite', char(suite), ...
                'when', datestr(now, 'yyyy-mm-ddTHH:MM:SS'));
            obj.writeJson(fullfile(run.dir, 'run.json'), meta);
            run.meta = meta;
        end

        function report = validateRun(obj, runDir)
            % Verify config hash, source-file hashes, artifact hashes and
            % config-required artifact completeness against files on disk.
            % Returns a struct of per-item checks; does not throw on a
            % hash mismatch (resumeRun does throw).
            meta = obj.readJson(fullfile(runDir, 'run.json'));
            if ~isfield(meta, 'schema') || ~strcmp(meta.schema, 'runstore-v1')
                error('chaos:io:RunStore', 'Unsupported run schema.');
            end
            manifest = obj.readJson(fullfile(runDir, 'manifest.json'));
            report = struct();
            report.dir = runDir;
            report.configOk = strcmp(meta.configSha256, ...
                chaos.io.sha256bytes(uint8(jsonencode(meta.config))));
            report.source = obj.checkFiles(meta.sourceManifest);
            report.artifacts = obj.checkArtifacts(runDir, manifest.files);
            report.required = obj.checkRequired(runDir, meta, manifest);
            report.allOk = report.configOk ...
                && all([report.source.ok]) && all([report.artifacts.ok]) ...
                && all([report.required.ok]);
        end
    end
    methods (Access = private)
        function id = makeId(~)
            persistent counter
            if isempty(counter), counter = 0; end
            counter = counter + 1;
            id = sprintf('%s_%d_%d', datestr(now, 'yyyymmdd_HHMMSS'), ...
                feature('getpid'), counter);
        end
        function writeJson(~, path, data)
            chaos.io.writeAtomic(path, jsonencode(data));
        end
        function data = readJson(~, path)
            data = jsondecode(fileread(path));
        end
        function t = toolboxVersions(~)
            % Installed products except MATLAB itself (its version is already
            % recorded in matlabVersion/matlabRelease).
            v = ver;
            t = struct('Name', {}, 'Version', {}, 'Release', {});
            for i = 1:numel(v)
                if strcmp(v(i).Name, 'MATLAB'), continue; end
                t(end+1).Name = v(i).Name; %#ok<AGROW>
                t(end).Version = v(i).Version; %#ok<AGROW>
                t(end).Release = v(i).Release; %#ok<AGROW>
            end
        end
        function reg = loadCheckpointRegistry(obj, runDir)
            p = fullfile(runDir, 'checkpoints.json');
            if isfile(p)
                reg = obj.readJson(p);
                if isempty(reg)
                    reg = struct('name', {}, 'relPath', {}, 'bytes', {}, 'sha256', {});
                end
            else
                reg = struct('name', {}, 'relPath', {}, 'bytes', {}, 'sha256', {});
            end
        end
        function mf = hashFiles(~, files)
            mf = struct('path', {}, 'sha256', {});
            for i = 1:numel(files)
                p = files{i};
                if ~isfile(p)
                    error('chaos:io:RunStore', 'Source file not found: %s', p);
                end
                mf(i).path = p; %#ok<AGROW>
                mf(i).sha256 = chaos.io.sha256file(p); %#ok<AGROW>
            end
        end

        function checks = checkFiles(~, mf)
            checks = struct('path', {}, 'ok', {});
            for i = 1:numel(mf)
                checks(i).path = mf(i).path; %#ok<AGROW>
                if ~isfile(mf(i).path)
                    checks(i).ok = false; %#ok<AGROW>
                else
                    checks(i).ok = strcmp(mf(i).sha256, ...
                        chaos.io.sha256file(mf(i).path)); %#ok<AGROW>
                end
            end
        end

        function checks = checkArtifacts(~, runDir, files)
            checks = struct('relPath', {}, 'ok', {});
            for i = 1:numel(files)
                checks(i).relPath = files(i).relPath; %#ok<AGROW>
                p = fullfile(runDir, files(i).relPath);
                if ~isfile(p)
                    checks(i).ok = false; %#ok<AGROW>
                else
                    d = dir(p);
                    checks(i).ok = strcmp(files(i).sha256, ...
                        chaos.io.sha256file(p)) && (files(i).bytes == d.bytes); %#ok<AGROW>
                end
            end
        end

        function checks = checkRequired(~, runDir, meta, manifest)
            checks = struct('relPath', {}, 'ok', {});
            if ~isfield(meta, 'config') || ~isstruct(meta.config) ...
                    || ~isfield(meta.config, 'requiredArtifacts')
                return;
            end
            req = meta.config.requiredArtifacts;
            % JSON roundtrips can yield a char, a cell of char, or a 1x1
            % cell wrapping the list; normalize to a plain cell of char.
            if ischar(req) || isstring(req)
                req = cellstr(req);
            elseif iscell(req) && numel(req) == 1 && iscell(req{1})
                req = req{1};
            end
            req = cellstr(req);
            files = manifest.files;
            for i = 1:numel(req)
                rel = req{i};
                checks(i).relPath = rel; %#ok<AGROW>
                p = fullfile(runDir, rel);
                idx = [];
                if isstruct(files) && ~isempty(files)
                    idx = find(strcmp({files.relPath}, rel), 1);
                end
                if isempty(idx) || ~isfile(p)
                    checks(i).ok = false; %#ok<AGROW>
                else
                    checks(i).ok = strcmp(files(idx).sha256, ...
                        chaos.io.sha256file(p)); %#ok<AGROW>
                end
            end
        end
    end
end
