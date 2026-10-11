{
  lib,
  python3Packages,
  librsvg,
}:

python3Packages.buildPythonApplication {
  pname = "testcard";
  version = "1.0.0";
  pyproject = true;

  src = lib.fileset.toSource {
    root = ../.;
    fileset = lib.fileset.unions [
      ../pyproject.toml
      ../README.md
      ../LICENSE
      ../src
      ../tests
    ];
  };

  build-system = [ python3Packages.setuptools ];

  # rsvg-convert renders PNG and PDF; SVG output and pixel cards need nothing.
  makeWrapperArgs = [
    "--prefix"
    "PATH"
    ":"
    (lib.makeBinPath [ librsvg ])
  ];

  nativeCheckInputs = [
    python3Packages.unittestCheckHook
    librsvg
  ];
  unittestFlagsArray = [
    "-s"
    "tests"
  ];
  pythonImportsCheck = [ "testcard" ];

  meta = {
    description = "TV test cards and display test patterns, drawn at any resolution";
    longDescription = ''
      testcard draws over 40 test cards and display test patterns (round
      broadcast cards, colour bars, PLUGE and black/white levels, gamma,
      greyscale ramps, zone plate, Siemens stars, multiburst, safe areas,
      overscan, LCD inversion patterns and more) for any resolution, as
      SVG, PNG or PDF.
    '';
    homepage = "https://github.com/hydrastro/testcard";
    changelog = "https://github.com/hydrastro/testcard/blob/main/CHANGELOG.md";
    license = lib.licenses.mit;
    mainProgram = "testcard";
    platforms = lib.platforms.all;
    maintainers = [ ];
  };
}
