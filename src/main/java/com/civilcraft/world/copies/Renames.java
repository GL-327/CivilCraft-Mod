package com.civilcraft.world.copies;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.player.Profile;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.research.Research;
import com.civilcraft.research.ResearchData;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.storage.LevelResource;
import org.jspecify.annotations.Nullable;

/**
 * The copies were filed by number before they were filed by letter and line. This holds which number became which name and
 * moves what was kept under the old numbers to the new names, once: the worlds' folders, the server's records and each
 * player's file. Each copy's old number stays its seed and the name of its files, so no ground changes.
 */
public final class Renames {
	/** Each old number and the label it is filed under now. */
	static final Map<String, String> LABELS = table(
		"2", "B1", "57", "C1", "74", "D1",
		"10", "B2", "46", "C2", "112", "D2",
		"6", "B3", "27", "C3", "68", "D3",
		"13", "B4", "35", "C4", "85", "D4",
		"3", "B5", "31", "C5", "91", "D5",
		"4", "B6", "40", "C6", "104", "D6",
		"5", "B7", "23", "C7", "79", "D7",
		"8", "B8", "63", "C8", "103", "D8",
		"12", "B9", "52", "C9", "100", "D9",
		"16", "B10", "19", "C10", "118", "D10",
		"103.5", "103.5", "124", "Bottom");
	/** The counted copies in the order they were reached, which the old research steps took three at a time. */
	static final List<String> OLD_ORDER = List.of("2", "3", "4", "5", "6", "8", "10", "12", "13", "16", "19", "23", "27", "31", "35", "40", "46", "52", "57", "63", "68",
		"74", "79", "85", "91", "100", "103", "104", "112", "118", "124");
	private static final int OLD_GROUP = 3;
	/** Version of the names in a player's copy file. */
	static final int NAMES = 1;
	static final String BACKUP = "civilcraft-before-copy-names";

	private static final Map<String, String> NUMBERS = new HashMap<>();

	static {
		LABELS.forEach((number, label) -> NUMBERS.put(label.toUpperCase(Locale.ROOT), number));
	}

	private Renames() {
	}

	private static Map<String, String> table(String... pairs) {
		Map<String, String> out = new LinkedHashMap<>();
		for (int i = 0; i < pairs.length; i += 2) {
			out.put(pairs[i], pairs[i + 1]);
		}
		return java.util.Collections.unmodifiableMap(out);
	}

	/** The label an old number is filed under now, or null when it was never a copy's number. */
	public static @Nullable String label(String oldNumber) {
		return LABELS.get(oldNumber);
	}

	/** The number a label had, or null for a copy that never had one. */
	public static @Nullable String oldNumber(String label) {
		return NUMBERS.get(label.toUpperCase(Locale.ROOT));
	}

	/** What a copy's files and seed go under: its old number when it had one, otherwise its label. */
	static String filedAs(String label) {
		String number = oldNumber(label);
		return number != null ? number : label.contains(".") ? label : label.toLowerCase(Locale.ROOT);
	}

	/** One saved name in the new names: an old number becomes its label and anything else is kept. */
	static String relabel(String saved) {
		String label = LABELS.get(saved);
		return label != null ? label : saved;
	}

	static Set<String> relabel(Collection<String> saved) {
		Set<String> out = new LinkedHashSet<>();
		for (String each : saved) {
			out.add(relabel(each));
		}
		return out;
	}

	/** A found structure, kept as {@code number:name}, under its copy's label. */
	static String relabelFound(String saved) {
		int colon = saved.indexOf(':');
		return colon < 0 ? saved : relabel(saved.substring(0, colon)) + saved.substring(colon);
	}

	/** The old numbers one old research step covered, or nothing when the id was no such step. */
	static List<String> oldStep(String nodeId) {
		if (!nodeId.startsWith("copies_")) {
			return List.of();
		}
		int tier;
		try {
			tier = Integer.parseInt(nodeId.substring("copies_".length()));
		} catch (NumberFormatException notOld) {
			return List.of();
		}
		int from = (tier - 2) * OLD_GROUP;
		return tier < 2 || from >= OLD_ORDER.size() ? List.of() : OLD_ORDER.subList(from, Math.min(from + OLD_GROUP, OLD_ORDER.size()));
	}

	/** The research someone had, in the new nodes: an old step of three copies becomes the node of each of the three. */
	static Set<String> research(Set<String> unlocked) {
		Set<String> out = new LinkedHashSet<>();
		for (String id : unlocked) {
			List<String> step = oldStep(id);
			if (step.isEmpty()) {
				out.add(id);
			} else {
				step.forEach(number -> out.add(CopyResearch.nodeId(relabel(number))));
			}
		}
		return out;
	}

	/** Moves what someone handed in to an old step over to the node of the copy whose ore it was. */
	static Map<String, Integer> handIns(Map<String, Integer> handedIn, Map<String, String> oreToLabel) {
		Map<String, Integer> out = new LinkedHashMap<>();
		handedIn.forEach((key, count) -> {
			int bar = key.indexOf('|');
			String node = bar < 0 ? key : key.substring(0, bar), item = bar < 0 ? "" : key.substring(bar + 1);
			String label = oldStep(node).isEmpty() ? null : oreToLabel.get(item);
			out.merge(label == null ? key : CopyResearch.nodeId(label) + "|" + item, count, Integer::sum);
		});
		return out;
	}

	/** One player's copy file in the new names. The first copy was open to everybody before, so it stays open to them. */
	static void relabel(CopyLog log) {
		Set<String> open = new LinkedHashSet<>(log.open);
		open.add("2");
		log.open = relabel(open);
		log.beaten = relabel(log.beaten);
		log.walked = relabel(log.walked);
		Set<String> found = new LinkedHashSet<>();
		log.found.forEach(each -> found.add(relabelFound(each)));
		log.found = found;
		if (log.away != null) {
			log.away = relabel(log.away);
		}
		log.names = NAMES;
	}

	// on the server

	static void init() {
		Profiles.onLoad(Renames::onLoad);
	}

	private static void onLoad(Profile profile) {
		CopyLog log = profile.get(CopyLog.KEY);
		if (log.names >= NAMES) {
			return;
		}
		if (!Profiles.backup("copy-names")) {
			return;
		}
		relabel(log);
		ResearchData research = Research.data(profile);
		research.unlocked = research(research.unlocked);
		Map<String, String> ores = new HashMap<>();
		for (Copy copy : Copies.ALL) {
			copy.ores().forEach(ore -> ores.put(ore.rawId(), copy.label));
		}
		research.handedIn = handIns(research.handedIn, ores);
		profile.markDirty();
		CivilCraft.LOGGER.info("Moved {}'s copies to the new names: {} open", profile.name(), log.open.size());
	}

	/** Moves the worlds' folders and the server's records once, after a backup of both. Runs as the server starts, before any copy opens. */
	static void server(MinecraftServer server) {
		CopyState state = CopyState.STORE.get();
		if (state.names >= NAMES) {
			return;
		}
		Path world = server.getWorldPath(LevelResource.ROOT);
		Path dimensions = world.resolve("dimensions").resolve(CivilCraft.MOD_ID);
		try {
			backup(world, dimensions);
			moveFolders(dimensions);
		} catch (IOException error) {
			CivilCraft.LOGGER.error("Could not move the copies to their new names. They stay as they were until the next start", error);
			return;
		}
		Map<String, CopyState.World> worlds = new LinkedHashMap<>();
		state.worlds.forEach((key, value) -> worlds.put(relabel(key), value));
		state.worlds = worlds;
		FallenPacks.relabel();
		state.names = NAMES;
		CopyState.changed();
		CivilCraft.LOGGER.info("The copies are filed under their new names");
	}

	/** Copies the records and the old worlds' folders into a folder of their own beside the world's, unless that was done already. */
	static void backup(Path world, Path dimensions) throws IOException {
		Path target = world.resolve(BACKUP);
		if (Files.exists(target)) {
			return;
		}
		Files.createDirectories(target);
		for (String store : List.of("copies.json", "fallen_packs.json")) {
			Path file = world.resolve(CivilCraft.MOD_ID).resolve(store);
			if (Files.isRegularFile(file)) {
				Files.copy(file, target.resolve(store), StandardCopyOption.REPLACE_EXISTING);
			}
		}
		for (String number : LABELS.keySet()) {
			Path folder = dimensions.resolve(oldFolder(number));
			if (Files.isDirectory(folder)) {
				copyTree(folder, target.resolve(oldFolder(number)));
			}
		}
	}

	private static void copyTree(Path from, Path to) throws IOException {
		try (Stream<Path> files = Files.walk(from)) {
			for (Path path : files.toList()) {
				Path into = to.resolve(from.relativize(path).toString());
				if (Files.isDirectory(path)) {
					Files.createDirectories(into);
				} else {
					Files.copy(path, into, StandardCopyOption.REPLACE_EXISTING);
				}
			}
		}
	}

	static String oldFolder(String number) {
		return "copy_" + number.replace('.', '_');
	}

	static String newFolder(String number) {
		return "copy_" + LABELS.get(number).toLowerCase(Locale.ROOT).replace('.', '_');
	}

	/** Renames each old world's folder to its label. A folder that already has a new one beside it is left alone. Returns what moved. */
	static List<String> moveFolders(Path dimensions) throws IOException {
		List<String> moved = new ArrayList<>();
		if (!Files.isDirectory(dimensions)) {
			return moved;
		}
		for (String number : LABELS.keySet()) {
			Path from = dimensions.resolve(oldFolder(number)), to = dimensions.resolve(newFolder(number));
			if (!from.equals(to) && Files.isDirectory(from) && !Files.exists(to)) {
				Files.move(from, to);
				moved.add(number);
			}
		}
		return moved;
	}
}
