package com.civilcraft.core.data;

import com.civilcraft.CivilCraft;
import java.io.IOException;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.function.Supplier;
import com.google.gson.JsonElement;
import com.google.gson.JsonParser;
import java.nio.file.StandardCopyOption;

/**
 * One Gson-serialised object saved as a single file under {@code <world>/civilcraft/}.
 * Declare stores as static fields; they load when a server starts and save on autosave and stop.
 */
public final class JsonStore<T> {
	/**
	 * The shape of the saved data. Raise it whenever a build changes what a file holds in a way an older build would misread.
	 * Every file carries it, a build that finds a lower number keeps a copy before it first writes, and a build that finds a
	 * higher number (after a rollback) keeps a copy of what the newer build wrote so nothing is lost by saving over it.
	 */
	public static final int DATA_VERSION = 1;
	static final String STAMP = "_dataVersion";

	private static final List<JsonStore<?>> ALL = new ArrayList<>();
	private static final ExecutorService IO = Executors.newSingleThreadExecutor(r -> {
		Thread t = new Thread(r, "civilcraft-io");
		t.setDaemon(true);
		return t;
	});
	/** Where stores live for the running server; null while none is running. */
	private static Path directory;

	private final String fileName;
	private final Class<T> type;
	private final Supplier<T> fresh;
	private Path file;
	private T value;
	private boolean dirty;

	JsonStore(String fileName, Class<T> type, Supplier<T> fresh) {
		this.fileName = fileName;
		this.type = type;
		this.fresh = fresh;
	}

	public static <T> JsonStore<T> open(String fileName, Class<T> type, Supplier<T> fresh) {
		JsonStore<T> store = new JsonStore<>(fileName, type, fresh);
		ALL.add(store);
		// A feature class is often first touched once the server is already up, long after loadAll ran.
		if (directory != null) {
			store.load(directory);
		}
		return store;
	}

	public static void loadAll(Path directory) {
		flushIo();
		JsonStore.directory = directory;
		for (JsonStore<?> store : ALL) {
			store.load(directory);
		}
	}

	public static void saveAll() {
		saveAll(false);
	}

	/** Saves dirty stores. When {@code async} is true, JSON is serialized on the server thread and written on the IO thread. */
	public static void saveAll(boolean async) {
		for (JsonStore<?> store : ALL) {
			store.save(async);
		}
	}

	/** Saves everything synchronously, flushes pending async writes and forgets loaded state. */
	public static void unloadAll() {
		for (JsonStore<?> store : ALL) {
			store.save(false);
			store.value = null;
			store.file = null;
		}
		flushIo();
		directory = null;
	}

	private static void flushIo() {
		try {
			IO.submit(() -> {
			}).get(5, TimeUnit.SECONDS);
		} catch (Exception ignored) {
		}
	}

	/** The file this store is saved in, or null before the world is loaded. */
	public @org.jspecify.annotations.Nullable Path file() {
		return file;
	}

	public T get() {
		if (value == null) {
			throw new IllegalStateException(fileName + " is not loaded, no server is running");
		}
		return value;
	}

	public void markDirty() {
		dirty = true;
	}

	/** Writes the file synchronously if something changed since the last save. */
	public void save() {
		save(false);
	}

	void save(boolean async) {
		if (value == null || !dirty) {
			return;
		}
		dirty = false;
		Path target = file;
		String json = stamp(Json.GSON.toJson(value));
		if (async) {
			IO.execute(() -> writeSafe(target, json));
		} else {
			writeSafe(target, json);
		}
	}

	private void writeSafe(Path target, String json) {
		try {
			Json.writeAtomically(target, json);
		} catch (IOException e) {
			dirty = true;
			CivilCraft.LOGGER.error("Could not save {}", target, e);
		}
	}

	/** Puts the data version first in a saved object. Anything that is not an object is left as it is. */
	static String stamp(String json) {
		if (!json.startsWith("{")) {
			return json;
		}
		String rest = json.substring(1);
		boolean empty = rest.strip().startsWith("}");
		return "{\n  \"" + STAMP + "\": " + DATA_VERSION + (empty ? "" : ",") + (empty ? "\n" : "") + rest;
	}

	/** The data version a file was written with, 0 for a file from before there were any. */
	static int versionOf(JsonElement root) {
		return root.isJsonObject() && root.getAsJsonObject().has(STAMP) ? root.getAsJsonObject().get(STAMP).getAsInt() : 0;
	}

	/** Keeps a copy of a file under a name that says why, once. */
	private static void keep(Path file, String reason) {
		Path copy = file.resolveSibling(file.getFileName() + "." + reason + ".bak");
		try {
			if (!Files.exists(copy)) {
				Files.copy(file, copy, StandardCopyOption.COPY_ATTRIBUTES);
			}
		} catch (IOException e) {
			CivilCraft.LOGGER.error("Could not keep a copy of {}", file, e);
		}
	}

	void load(Path directory) {
		file = directory.resolve(fileName);
		dirty = false;
		value = null;
		if (Files.exists(file)) {
			try (Reader reader = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {
				JsonElement root = JsonParser.parseReader(reader);
				value = Json.GSON.fromJson(root, type);
				int found = versionOf(root);
				if (value != null && found > DATA_VERSION) {
					CivilCraft.LOGGER.warn("{} was written by a newer build (data version {}, this build knows {}). A copy is kept before it is saved over.", file, found, DATA_VERSION);
					keep(file, "from-v" + found);
				} else if (value != null && found < DATA_VERSION) {
					keep(file, "before-v" + DATA_VERSION);
				}
			} catch (RuntimeException e) {
				// Not only bad JSON: a damaged position or name inside good JSON throws something else.
				CivilCraft.LOGGER.error("{} is corrupt: {}", file, e.getMessage());
			} catch (IOException e) {
				throw new IllegalStateException("Could not read " + file, e);
			}
			if (value == null) {
				Json.quarantine(file);
			}
		}
		if (value == null) {
			value = fresh.get();
			dirty = true;
		}
	}
}
