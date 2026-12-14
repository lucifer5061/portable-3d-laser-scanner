function reconstruct_volumetric(pcdFile, voxelSize, outputFile)
%RECONSTRUCT_VOLUMETRIC Voxel/isosurface reconstruction of an indoor PCD scan.
%
%   reconstruct_volumetric("world_scan.pcd", 0.05)
%   reconstruct_volumetric("world_scan.pcd", 0.05, "reconstruction.fig")
%
%   This reproduces the MATLAB comparison from the thesis: fill gaps with
%   morphological closing, smooth the volume, and extract an isosurface.
%   The result is intentionally smoother/blobbier than Open3D Alpha Shape.
%
%   Requires the Image Processing Toolbox for strel/imclose.

if nargin < 1 || isempty(pcdFile)
    pcdFile = "world_scan.pcd";
end
if nargin < 2 || isempty(voxelSize)
    voxelSize = 0.05;   % metres
end
if nargin < 3
    outputFile = "";
end

% ---- load ---------------------------------------------------------------
ptCloud = pcread(pcdFile);
fprintf("Loaded %d points\n", ptCloud.Count);

figure("Name", "Raw scan");
pcshow(ptCloud);
title("Original indoor point cloud");
xlabel("X (m)"); ylabel("Y (m)"); zlabel("Z (m)");

% ---- downsample ---------------------------------------------------------
grid = pcdownsample(ptCloud, "gridAverage", voxelSize);
pts = grid.Location;
fprintf("Voxel grid: %d points at %.3f m\n", grid.Count, voxelSize);

% ---- occupancy grid -----------------------------------------------------
minCorner = min(pts) - 2 * voxelSize;
maxCorner = max(pts) + 2 * voxelSize;
dims = ceil((maxCorner - minCorner) / voxelSize) + 1;

occ = false(dims);
idx = round((pts - minCorner) / voxelSize) + 1;
idx = max(idx, 1);
for k = 1:dims(3)
    idx(k, :) = min(idx(k, :), dims); %#ok<NASGU>
end
idx(:, 1) = min(idx(:, 1), dims(1));
idx(:, 2) = min(idx(:, 2), dims(2));
idx(:, 3) = min(idx(:, 3), dims(3));
occ(sub2ind(dims, idx(:, 1), idx(:, 2), idx(:, 3))) = true;

% ---- fill gaps and smooth ----------------------------------------------
se = strel("sphere", 2);
occ = imclose(occ, se);
occ = smooth3(double(occ), "gaussian", 5);

% ---- isosurface ---------------------------------------------------------
[f, v] = isosurface(occ, 0.5);
v = v .* voxelSize + minCorner;

figure("Name", "Volumetric reconstruction");
patch("Vertices", v, "Faces", f, ...
      "FaceColor", [0.55 0.70 0.85], ...
      "EdgeColor", "none", ...
      "FaceAlpha", 1.0);
axis equal;
grid on;
view(3);
camlight;
lighting gouraud;
title("Voxel-based reconstruction (MATLAB)");
xlabel("X (m)"); ylabel("Y (m)"); zlabel("Z (m)");

if strlength(string(outputFile)) > 0
    savefig(outputFile);
    fprintf("Saved figure to %s\n", outputFile);
end

end
