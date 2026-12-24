package com.civilcraft.core.player;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Tasks;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;
import java.util.stream.Stream;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.minecraft.server.level.ServerPlayer;

/** Per-player persisted data at {@code <world>/civilcraft/players/<uuid>.json}. */
public final class Profiles {
	private static final int OFFLINE_KEEP_TICKS = 20 * 60 * 5;

	private record Cached(Profile profile, long lastUsed) {
	}

	private static final Map<UUID, Profile> ONLINE = new HashMap<>();
	private static final Map<UUID, Cached> OFFLINE = new HashMap<>();
	private static Path directory;

	private Profiles() {
	}

	/** Told once for each profile read from disk, after it is cached, so a listener may use {@link #of(UUID)} freely. */
	private static final List<Consumer<Profile>> LOAD_LISTENERS = new ArrayList<>();

	public static void onLoad(Consumer<Profile> listener) {
		LOAD_LISTENERS.add(listener);
	}

	/**
	 * Copies the profiles folder to a sibling folder named {@code players-<name>}, once. The copy is made beside it and renamed when it is whole. True if the copy exists afterwards.
	 * A profile that is still unchanged on disk is what goes into it.
	 */
	public static boolean backup(String name) {
		if (directory == null) {
			return false;
		}
		Path target = directory.resolveSibling(directory.getFileName() + "-" + name);
		if (Files.exists(target)) {
			return true;
		}
		// Written under another name and renamed when whole, so a crash half way never leaves a folder that counts as done.
		Path partial = directory.resolveSibling(directory.getFileName() + "-" + name + ".partial");
		try {
			deleteTree(partial);
			Files.createDirectories(partial);
			if (Files.isDirectory(directory)) {
				try (Stream<Path> files = Files.list(directory)) {
					for (Path file : (Iterable<Path>) files::iterator) {
						if (Files.isRegularFile(file)) {
							Files.copy(file, partial.resolve(file.getFileName()), StandardCopyOption.REPLACE_EXISTING);
						}
					}
				}
			}
			try {
				Files.move(partial, target, StandardCopyOption.ATOMIC_MOVE);
			} catch (java.nio.file.AtomicMoveNotSupportedException e) {
				Files.move(partial, target);
			}
			return true;
		} catch (IOException e) {
			CivilCraft.LOGGER.error("Could not back up the profiles to {}", target, e);
			return false;
		}
	}

	private static void deleteTree(Path folder) throws IOException {
		if (!Files.exists(folder)) {
			return;
		}
		try (Stream<Path> walk = Files.walk(folder)) {
			for (Path each : walk.sorted(java.util.Comparator.reverseOrder()).toList()) {
				Files.delete(each);
			}
		}
	}

	public static void init() {
		ServerPlayerEvents.JOIN.register(player -> of(player).setName(player.getPlainTextName()));
		ServerPlayerEvents.LEAVE.register(Profiles::release);
	}

	/** Called when a server starts, with {@code <world>/civilcraft}. */
	public static void start(Path rootDirectory) {
		directory = rootDirectory.resolve("players");
		ONLINE.clear();
		OFFLINE.clear();
	}

	public static void stop() {
		saveAll();
		ONLINE.clear();
		OFFLINE.clear();
		directory = null;
	}

	public static Profile of(ServerPlayer player) {
		Profile profile = ONLINE.get(player.getUUID());
		if (profile == null) {
			boolean fromDisk = !OFFLINE.containsKey(player.getUUID());
			profile = take(player.getUUID());
			ONLINE.put(player.getUUID(), profile);
			if (fromDisk) {
				loaded(profile);
			}
		}
		return profile;
	}

	/** Online players share one instance with {@link #of(ServerPlayer)}; anyone else is loaded from disk and cached for a few minutes. */
	public static Profile of(UUID id) {
		Profile online = ONLINE.get(id);
		if (online != null) {
			return online;
		}
		Cached cached = OFFLINE.get(id);
		Profile profile = cached != null ? cached.profile : load(id);
		OFFLINE.put(id, new Cached(profile, Tasks.tick()));
		if (cached == null) {
			loaded(profile);
		}
		return profile;
	}

	public static Collection<Profile> online() {
		return List.copyOf(ONLINE.values());
	}

	/** Writes every profile that changed; also drops offline profiles nobody has asked for lately. */
	public static void saveAll() {
		for (Profile profile : ONLINE.values()) {
			save(profile);
		}
		List<UUID> expired = new ArrayList<>();
		long now = Tasks.tick();
		for (Map.Entry<UUID, Cached> entry : OFFLINE.entrySet()) {
			save(entry.getValue().profile);
			if (now - entry.getValue().lastUsed > OFFLINE_KEEP_TICKS) {
				expired.add(entry.getKey());
			}
		}
		expired.forEach(OFFLINE::remove);
	}

	private static void release(ServerPlayer player) {
		Profile profile = ONLINE.remove(player.getUUID());
		if (profile != null) {
			save(profile);
			OFFLINE.put(player.getUUID(), new Cached(profile, Tasks.tick()));
		}
	}

	private static void loaded(Profile profile) {
		for (Consumer<Profile> listener : LOAD_LISTENERS) {
			try {
				listener.accept(profile);
			} catch (RuntimeException e) {
				CivilCraft.LOGGER.error("A load listener failed for {}", profile.name(), e);
			}
		}
	}

	private static Profile take(UUID id) {
		Cached cached = OFFLINE.remove(id);
		return cached != null ? cached.profile : load(id);
	}

	private static Profile load(UUID id) {
		return Profile.read(id, fileOf(id));
	}

	private static void save(Profile profile) {
		if (!profile.isDirty()) {
			return;
		}
		try {
			profile.write(fileOf(profile.id()));
		} catch (IOException e) {
			CivilCraft.LOGGER.error("Could not save profile of {}", profile.name(), e);
		}
	}

	private static Path fileOf(UUID id) {
		if (directory == null) {
			throw new IllegalStateException("No server is running");
		}
		return directory.resolve(id + ".json");
	}
}
