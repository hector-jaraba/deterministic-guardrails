import java.lang.module.ModuleFinder;
import java.nio.file.Path;

public class Boundaries {
    public static void main(String[] args) {
        var modules = ModuleFinder.of(Path.of(args[0]));
        var domain = modules.find("shop.domain").orElseThrow().descriptor();
        for (var edge : domain.requires()) {
            if (edge.name().equals("shop.storage")) {
                throw new AssertionError("Move storage access out of shop.domain");
            }
        }
    }
}
