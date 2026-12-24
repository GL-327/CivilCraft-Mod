import com.sun.jdi.Bootstrap;
import com.sun.jdi.ReferenceType;
import com.sun.jdi.VirtualMachine;
import com.sun.jdi.connect.AttachingConnector;
import com.sun.jdi.connect.Connector;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;

/**
 * Puts changed method bodies into a running server without a restart.
 *
 *   java --add-modules jdk.jdi tools/hotswap/HotSwap.java PORT CLASSES_DIR SNAPSHOT_DIR [--dry-run]
 *
 * CLASSES_DIR is the folder the new build wrote its classes to (build-alt/classes/java/main). SNAPSHOT_DIR holds the classes
 * of the build the server is running, as a copy; the first run with an empty one takes a snapshot and changes nothing.
 * Java can only swap method bodies. A class with a new field, method or parent, a class that is new, and the mixin classes
 * (the game has already merged them into the classes they target) are listed as needing a restart.
 * Exit code 0: everything changed was swapped or there was nothing to swap. 2: something needs a restart. 1: could not connect or other error.
 * The port must only listen on 127.0.0.1: the debug port is full control of the server.
 */
public final class HotSwap {
	public static void main(String[] args) throws Exception {
		if (args.length < 3) {
			System.err.println("usage: HotSwap PORT CLASSES_DIR SNAPSHOT_DIR [--dry-run]");
			System.exit(1);
		}
		int port = Integer.parseInt(args[0]);
		Path classes = Path.of(args[1]);
		Path snapshot = Path.of(args[2]);
		boolean dry = args.length > 3 && args[3].equals("--dry-run");
		boolean firstRun = !Files.isDirectory(snapshot) || isEmpty(snapshot);

		Map<String, byte[]> changed = new HashMap<>();
		List<String> needsRestart = new ArrayList<>();
		for (Path file : classFiles(classes)) {
			String name = classes.relativize(file).toString().replace('\\', '/');
			byte[] now = Files.readAllBytes(file);
			Path old = snapshot.resolve(name);
			if (!Files.exists(old)) {
				if (!firstRun) {
					needsRestart.add(name + " is new");
				}
			} else if (!sameBytes(now, Files.readAllBytes(old))) {
				if (name.startsWith("com/civilcraft/mixin/")) {
					needsRestart.add(name + " is a mixin class");
				} else {
					changed.put(name, now);
				}
			}
		}
		if (firstRun) {
			copyTree(classes, snapshot);
			System.out.println("First run: took a snapshot of " + classes + " and changed nothing.");
			return;
		}
		System.out.println(changed.size() + " changed classes, " + needsRestart.size() + " need a restart already.");
		if (changed.isEmpty() || dry) {
			needsRestart.forEach(line -> System.out.println("restart: " + line));
			changed.keySet().forEach(name -> System.out.println("would swap: " + name));
			System.exit(needsRestart.isEmpty() ? 0 : 2);
		}

		AttachingConnector connector = Bootstrap.virtualMachineManager().attachingConnectors().stream()
			.filter(each -> each.transport().name().equals("dt_socket")).findFirst().orElseThrow();
		Map<String, Connector.Argument> arguments = connector.defaultArguments();
		arguments.get("hostname").setValue("127.0.0.1");
		arguments.get("port").setValue(Integer.toString(port));
		VirtualMachine vm;
		try {
			vm = connector.attach(arguments);
		} catch (IOException e) {
			System.err.println("Could not attach to 127.0.0.1:" + port + ". Is the server running with the debug agent? " + e.getMessage());
			System.exit(1);
			return;
		}
		int swapped = 0;
		try {
			for (Map.Entry<String, byte[]> entry : changed.entrySet()) {
				String className = entry.getKey().substring(0, entry.getKey().length() - ".class".length()).replace('/', '.');
				List<ReferenceType> loaded = vm.classesByName(className);
				if (loaded.isEmpty()) {
					// Not loaded yet, so the next load reads the new file from the classpath.
					needsRestart.add(entry.getKey() + " is not loaded yet; its new version is only used after a restart");
					continue;
				}
				try {
					vm.redefineClasses(Map.of(loaded.get(0), entry.getValue()));
					Files.write(snapshot.resolve(entry.getKey()), entry.getValue());
					swapped++;
					System.out.println("swapped: " + className);
				} catch (UnsupportedOperationException | LinkageError e) {
					needsRestart.add(entry.getKey() + " changed its shape (" + e.getClass().getSimpleName() + ")");
				}
			}
		} finally {
			vm.dispose();
		}
		System.out.println(swapped + " swapped.");
		needsRestart.forEach(line -> System.out.println("restart: " + line));
		System.exit(needsRestart.isEmpty() ? 0 : 2);
	}

	private static boolean isEmpty(Path folder) throws IOException {
		try (Stream<Path> list = Files.list(folder)) {
			return list.findAny().isEmpty();
		}
	}

	private static List<Path> classFiles(Path root) throws IOException {
		try (Stream<Path> walk = Files.walk(root)) {
			return walk.filter(file -> file.toString().endsWith(".class")).sorted().toList();
		}
	}

	private static boolean sameBytes(byte[] a, byte[] b) throws Exception {
		MessageDigest digest = MessageDigest.getInstance("SHA-256");
		return HexFormat.of().formatHex(digest.digest(a)).equals(HexFormat.of().formatHex(digest.digest(b)));
	}

	private static void copyTree(Path from, Path to) throws IOException {
		for (Path file : classFiles(from)) {
			Path target = to.resolve(from.relativize(file));
			Files.createDirectories(target.getParent());
			Files.copy(file, target);
		}
	}
}
