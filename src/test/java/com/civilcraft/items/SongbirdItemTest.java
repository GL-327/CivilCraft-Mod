package com.civilcraft.items;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.content.ItemContent;
import com.civilcraft.items.ability.songbird.Songbird;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Stream;
import net.minecraft.world.item.Items;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The Songbird's Requiem as an item: what it is, that nothing hands it out, and that the pack has its model and its whistle. */
class SongbirdItemTest {
	private static final Path ASSETS = Path.of("src/main/resources/assets/civilcraft");
	private static final int TAKES = 6;

	@BeforeAll
	static void content() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	@AfterAll
	static void clean() {
		TestItems.reset();
	}

	private static CustomItem item() {
		CustomItem item = CustomItems.get(Songbird.MACE);
		assertNotNull(item);
		return item;
	}

	@Test
	void itIsAMythicMaceOnAVanillaMaceAndTheStrongestMaceThereIs() {
		CustomItem item = item();
		assertEquals(ItemKind.MACE, item.kind());
		assertEquals(Rarity.MYTHIC, item.rarity());
		assertEquals(Items.MACE, item.look().base());
		double best = 0;
		String name = "";
		for (CustomItem other : CustomItems.all()) {
			double damage = other.stats().get(com.civilcraft.stats.Stat.DAMAGE);
			if (other.kind() == ItemKind.MACE && other != item && damage > best) {
				best = damage;
				name = other.id();
			}
		}
		assertTrue(item.stats().get(com.civilcraft.stats.Stat.DAMAGE) > best, "the strongest other mace is " + name + " at " + best);
	}

	@Test
	void nobodyCraftsItNothingDropsItAndNoStoreBuysOrSellsIt() {
		assertTrue(Recipes.byResult(Songbird.MACE).isEmpty());
		assertEquals(Source.EVENT, item().source());
		assertEquals(0, item().sellPrice());
	}

	@Test
	void anAdminCanHandItOutAndItComesBackAsTheSameItem() {
		assertTrue(CustomItems.exists(Songbird.MACE));
		var stack = CustomItems.stack(Songbird.MACE, 1);
		assertEquals(Songbird.MACE, CustomItems.idOf(stack));
		assertTrue(Songbird.is(stack));
		assertFalse(Songbird.is(CustomItems.stack("cairn_mace", 1)));
	}

	@Test
	void itsTextIsPlainAndItDoesNotNameWhyItExists() {
		List<String> text = new ArrayList<>(List.of(item().name()));
		text.addAll(item().lore());
		item().abilities().forEach(ability -> text.add(ability.name() + " " + ability.description()));
		for (String line : text) {
			assertFalse(line.contains("—") || line.contains("–"), line);
			assertFalse(line.toLowerCase().contains("charadrius"), "the reason is the owner's to pick: " + line);
		}
		assertTrue(item().abilities().size() == 3);
	}

	@Test
	void itHasItsModelAndHeldMotion() throws IOException {
		assertTrue(Files.exists(ASSETS.resolve("models/item/songbirds_requiem.json")));
		JsonObject motions = JsonParser.parseString(Files.readString(ASSETS.resolve("held_motions.json"))).getAsJsonObject();
		assertTrue(motions.has(Songbird.MACE));
	}

	@Test
	void theNoteSpritesAreInThePack() {
		for (String name : List.of("note_quaver", "note_crotchet", "note_pair", "note_sharp")) {
			assertTrue(Files.exists(ASSETS.resolve("textures/item/fx/" + name + ".png")), name);
			assertTrue(com.civilcraft.vfx.Fx.SPRITES.contains(name), name);
		}
	}

	@Test
	void theWhistleIsAnEventWithSixTakesAndEveryTakeIsAMonoOggFile() throws IOException {
		JsonObject sounds = JsonParser.parseString(Files.readString(ASSETS.resolve("sounds.json"))).getAsJsonObject();
		assertTrue(sounds.has("songbird.whistle"));
		var takes = sounds.getAsJsonObject("songbird.whistle").getAsJsonArray("sounds");
		assertEquals(TAKES, takes.size());
		for (var take : takes) {
			String name = take.getAsJsonObject().get("name").getAsString();
			assertTrue(name.startsWith("civilcraft:songbird/"), name);
			Path file = ASSETS.resolve("sounds/" + name.substring("civilcraft:".length()) + ".ogg");
			assertTrue(Files.exists(file), file.toString());
			byte[] head = Files.readAllBytes(file);
			assertEquals("OggS", new String(head, 0, 4, StandardCharsets.US_ASCII));
			// The Vorbis identification header: packet type 1, "vorbis", version 0 and then the channel count, which has to be one.
			int at = indexOf(head, "\u0001vorbis".getBytes(StandardCharsets.ISO_8859_1));
			assertTrue(at > 0, file + " is not Vorbis");
			assertEquals(1, head[at + 11], file + " is not mono");
			assertEquals(44100, (head[at + 12] & 0xFF) | (head[at + 13] & 0xFF) << 8 | (head[at + 14] & 0xFF) << 16, file + " is not 44.1 kHz");
		}
		try (Stream<Path> files = Files.list(ASSETS.resolve("sounds/songbird"))) {
			assertEquals(TAKES, files.filter(f -> f.toString().endsWith(".ogg")).count(), "a take that nothing names");
		}
	}

	private static int indexOf(byte[] data, byte[] pattern) {
		for (int i = 0; i + pattern.length <= data.length; i++) {
			int j = 0;
			while (j < pattern.length && data[i + j] == pattern[j]) {
				j++;
			}
			if (j == pattern.length) {
				return i;
			}
		}
		return -1;
	}
}
