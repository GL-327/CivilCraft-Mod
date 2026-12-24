package com.civilcraft.fishing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class LogRewardsTest {
	private static final Sizing.Size SMALL = new Sizing.Size(10, 100, 0.1);
	private static final Sizing.Size TROPHY = new Sizing.Size(10, 100, 0.95);

	@Test
	void everySpeciesIsOnExactlyOnePageAndEveryPageHasFish() {
		int total = 0;
		for (LogRewards.Section section : LogRewards.Section.values()) {
			List<Fish> page = LogRewards.page(section);
			assertFalse(page.isEmpty(), section + " is empty");
			total += page.size();
		}
		assertEquals(FishCatalog.all().size(), total);
		assertEquals(LogRewards.Section.ODD, LogRewards.Section.of(FishCatalog.byId("hollow_herring")));
		assertEquals(LogRewards.Section.COLD, LogRewards.Section.of(FishCatalog.byId("halibut")));
		assertEquals(LogRewards.Section.WARM, LogRewards.Section.of(FishCatalog.byId("grouper")));
		assertEquals(LogRewards.Section.CAVE, LogRewards.Section.of(FishCatalog.byId("olm")));
		assertEquals(LogRewards.Section.SEA, LogRewards.Section.of(FishCatalog.byId("tuna")));
		assertEquals(LogRewards.Section.RIVER, LogRewards.Section.of(FishCatalog.byId("salmon")));
	}

	@Test
	void rewardsAreUniqueAndGrowWithTheAsk() {
		Set<String> ids = new HashSet<>();
		long last = 0;
		for (LogRewards.Reward reward : LogRewards.all()) {
			assertTrue(ids.add(reward.id()), reward.id());
			assertTrue(reward.coins() > 0 && reward.xp() > 0);
			assertFalse(reward.name().contains("—") || reward.describe().contains("—"));
			if (reward.id().startsWith("kinds_") && !reward.id().equals("kinds_all")) {
				assertTrue(reward.coins() > last);
				last = reward.coins();
			}
		}
		assertTrue(LogRewards.totalCoins() < 400_000, "the whole log is a one time prize, not an income");
	}

	@Test
	void progressAndPayingFollowTheBook() {
		AnglerBook book = new AnglerBook();
		assertTrue(LogRewards.ready(book).isEmpty());
		List<Fish> custom = FishCatalog.custom();
		for (int i = 0; i < 5; i++) {
			book.record(custom.get(i), SMALL);
		}
		List<LogRewards.Reward> ready = LogRewards.ready(book);
		assertEquals(List.of("kinds_5"), ready.stream().map(LogRewards.Reward::id).toList());
		book.claimed.add("kinds_5");
		assertTrue(LogRewards.ready(book).isEmpty());
		assertEquals(10, LogRewards.progress(book, LogRewards.all().get(1))[1]);
		assertEquals(5, LogRewards.progress(book, LogRewards.all().get(1))[0]);
	}

	@Test
	void aWholePagePaysAndTrophiesCount() {
		AnglerBook book = new AnglerBook();
		for (Fish fish : LogRewards.page(LogRewards.Section.WARM)) {
			book.record(fish, SMALL);
		}
		assertTrue(LogRewards.ready(book).stream().anyMatch(reward -> reward.id().equals("page_warm")));
		assertFalse(LogRewards.ready(book).stream().anyMatch(reward -> reward.id().equals("trophy_1")));
		book.record(FishCatalog.byId("manta"), TROPHY);
		assertTrue(LogRewards.ready(book).stream().anyMatch(reward -> reward.id().equals("trophy_1")));
		assertEquals(1, LogRewards.trophies(book));
	}
}
