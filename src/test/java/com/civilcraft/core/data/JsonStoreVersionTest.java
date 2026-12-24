package com.civilcraft.core.data;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class JsonStoreVersionTest {
	static class Data {
		int count = 1;
		String label = "fresh";
	}

	@TempDir
	Path folder;

	private JsonStore<Data> store() {
		JsonStore<Data> store = new JsonStore<>("data.json", Data.class, Data::new);
		store.load(folder);
		return store;
	}

	@Test
	void everySavedFileCarriesTheDataVersion() throws IOException {
		JsonStore<Data> store = store();
		store.markDirty();
		store.save();
		String text = Files.readString(folder.resolve("data.json"));
		assertEquals(JsonStore.DATA_VERSION, JsonParser.parseString(text).getAsJsonObject().get(JsonStore.STAMP).getAsInt());
		assertTrue(text.contains("\"label\": \"fresh\""));
	}

	@Test
	void aStampedFileReadsBackWithItsValues() throws IOException {
		JsonStore<Data> first = store();
		first.get().count = 7;
		first.markDirty();
		first.save();
		assertEquals(7, store().get().count);
		assertFalse(Files.exists(folder.resolve("data.json.before-v1.bak")));
	}

	@Test
	void aFileFromBeforeTheVersionsIsCopiedFirstAndStillLoads() throws IOException {
		Files.writeString(folder.resolve("data.json"), "{\"count\": 5, \"label\": \"old\"}");
		JsonStore<Data> store = store();
		assertEquals(5, store.get().count);
		assertTrue(Files.exists(folder.resolve("data.json.before-v1.bak")));
		assertTrue(Files.readString(folder.resolve("data.json.before-v1.bak")).contains("\"old\""));
	}

	@Test
	void aFileFromANewerBuildIsKeptBeforeThisBuildSavesOverIt() throws IOException {
		Files.writeString(folder.resolve("data.json"), "{\"_dataVersion\": 9, \"count\": 3, \"label\": \"future\", \"extra\": [1, 2]}");
		JsonStore<Data> store = store();
		assertEquals(3, store.get().count);
		store.markDirty();
		store.save();
		assertTrue(Files.readString(folder.resolve("data.json.from-v9.bak")).contains("\"extra\""));
		assertEquals(JsonStore.DATA_VERSION, JsonParser.parseString(Files.readString(folder.resolve("data.json"))).getAsJsonObject().get(JsonStore.STAMP).getAsInt());
	}

	@Test
	void anOlderBuildReadsAFileWrittenWithTheStampBecauseUnknownFieldsAreIgnored() throws IOException {
		JsonStore<Data> store = store();
		store.markDirty();
		store.save();
		Data old = com.civilcraft.core.data.Json.GSON.fromJson(Files.readString(folder.resolve("data.json")), Data.class);
		assertEquals("fresh", old.label);
	}

	@Test
	void emptyObjectsAreStampedToo() {
		assertEquals("{\n  \"_dataVersion\": 1\n}", JsonStore.stamp("{}"));
		assertEquals("[1]", JsonStore.stamp("[1]"));
	}
}
