import com.comsol.model.Model;
import com.comsol.model.util.ModelUtil;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class ExportLab3 {
    private static final double SIGMA = 5.998e7;
    private static final double MU0 = 4e-7 * Math.PI;
    private static final Pattern MODEL_NAME = Pattern.compile("model_(\\d+)Hz_.*\\.csv");

    public static void main(String[] args) throws IOException {
        Path directory = Paths.get("wyniki").toAbsolutePath();
        int saved = 0;
        try (DirectoryStream<Path> inputs = Files.newDirectoryStream(directory, "model_*.csv")) {
            for (Path input : inputs) {
                String filename = input.getFileName().toString();
                Matcher name = MODEL_NAME.matcher(filename);
                if (!name.matches()) {
                    throw new IOException("Invalid frequency in filename: " + filename);
                }
                int frequency = Integer.parseInt(name.group(1));
                String stem = filename.substring(0, filename.length() - 4);
                double[][] polygon = readPolygon(input);
                Model model = ModelUtil.create("Lab3");
                try {
                    configure(model, polygon, frequency);
                    model.label(stem + ".mph");
                    Path output = directory.resolve(stem + ".mph");
                    model.save(output.toString());
                    System.out.println("Saved " + output);
                    saved++;
                } finally {
                    ModelUtil.remove("Lab3");
                }
            }
        }
        if (saved == 0) {
            throw new IOException("No model_*.csv files found in " + directory);
        }
    }

    private static double[][] readPolygon(Path input) throws IOException {
        List<String> lines = Files.readAllLines(input, StandardCharsets.UTF_8);
        if (lines.size() < 3) {
            throw new IOException("Polygon needs at least three points: " + input);
        }
        double[][] points = new double[lines.size()][2];
        for (int i = 0; i < lines.size(); i++) {
            String[] coordinates = lines.get(i).split(",", -1);
            if (coordinates.length != 2) {
                throw new IOException("Expected columns r,z in " + input + " at line " + (i + 1));
            }
            for (int j = 0; j < 2; j++) {
                points[i][j] = Double.parseDouble(coordinates[j]);
                if (!Double.isFinite(points[i][j])) {
                    throw new IOException("Non-finite polygon coordinate in " + input);
                }
            }
        }
        return points;
    }

    private static void configure(Model model, double[][] polygon, int frequency) {
        model.component().create("comp1", true);
        var component = model.component("comp1");
        component.geom().create("geom1", 2);
        var geometry = component.geom("geom1");
        geometry.axisymmetric(true);
        geometry.lengthUnit("m");
        geometry.create("air", "Rectangle");
        geometry.feature("air").set("pos", new double[]{0, -0.5});
        geometry.feature("air").set("size", new double[]{0.5, 1});

        geometry.create("shield", "Polygon");
        geometry.feature("shield").set("source", "table");
        geometry.feature("shield").set("type", "solid");
        geometry.feature("shield").set("table", polygon);
        geometry.feature("shield").set("selresult", "on");
        geometry.run();

        addMaterial(model, "airMaterial", "Air", "0[S/m]");
        addMaterial(model, "copper", "Copper", "5.998e7[S/m]");
        component.material("copper").selection().named("geom1_shield_dom");

        selectBoundary(model, "right", 0.49999, 0.50001, -0.50001, 0.50001);
        selectBoundary(model, "bottom", -0.00001, 0.50001, -0.50001, -0.49999);
        selectBoundary(model, "top", -0.00001, 0.50001, 0.49999, 0.50001);
        component.selection().create("ends", "Union");
        component.selection("ends").set("entitydim", 1);
        component.selection("ends").set("input", new String[]{"bottom", "top"});

        component.physics().create("mf", "InductionCurrents", "geom1");
        var magnetic = component.physics("mf");
        magnetic.create("scu1", "SurfaceCurrent", 1);
        magnetic.feature("scu1").selection().named("right");
        magnetic.feature("scu1").set("Js0", new String[]{"0", "1e3", "0"});
        magnetic.create("pmc1", "PerfectMagneticConductor", 1);
        magnetic.feature("pmc1").selection().named("ends");

        component.mesh().create("mesh1");
        var mesh = component.mesh("mesh1");
        mesh.feature("size").set("hauto", 1);
        mesh.create("ftri1", "FreeTri");
        mesh.feature("ftri1").create("szcu", "Size");
        var copperSize = mesh.feature("ftri1").feature("szcu");
        copperSize.selection().geom("geom1", 2);
        copperSize.selection().set(component.selection("geom1_shield_dom").entities(2));
        copperSize.set("custom", "on");
        copperSize.set("hmaxactive", "on");
        double skinDepth = Math.sqrt(2 / (2 * Math.PI * frequency * MU0 * SIGMA));
        copperSize.set("hmax", Math.min(0.001 / 3, skinDepth / 2));
        mesh.run();

        model.study().create("std1");
        model.study("std1").create("freq", "Frequency");
        model.study("std1").feature("freq").set("plist", Integer.toString(frequency));
        model.study("std1").run();

        model.result().create("field", "PlotGroup2D");
        model.result("field").label("Magnetic flux density");
        model.result("field").create("surface", "Surface");
        model.result("field").feature("surface").set("expr", "mf.normB");
        model.result("field").run();
    }

    private static void addMaterial(Model model, String tag, String label, String conductivity) {
        var materials = model.component("comp1").material();
        materials.create(tag, "Common");
        var material = model.component("comp1").material(tag);
        material.label(label);
        material.propertyGroup("def").set("relpermeability", isotropic("1"));
        material.propertyGroup("def").set("relpermittivity", isotropic("1"));
        material.propertyGroup("def").set("electricconductivity", isotropic(conductivity));
    }

    private static String[] isotropic(String value) {
        return new String[]{value, "0", "0", "0", value, "0", "0", "0", value};
    }

    private static void selectBoundary(Model model, String tag, double rmin, double rmax,
                                       double zmin, double zmax) {
        var component = model.component("comp1");
        component.selection().create(tag, "Box");
        var boundary = component.selection(tag);
        boundary.set("entitydim", 1);
        boundary.set("condition", "inside");
        boundary.set("xmin", rmin);
        boundary.set("xmax", rmax);
        boundary.set("ymin", zmin);
        boundary.set("ymax", zmax);
        if (boundary.entities(1).length != 1) {
            throw new IllegalStateException("Expected one outer boundary for " + tag);
        }
    }
}
