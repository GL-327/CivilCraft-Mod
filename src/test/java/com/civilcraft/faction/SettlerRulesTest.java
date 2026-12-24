package com.civilcraft.faction;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class SettlerRulesTest {
	@Test
	void aSettlerPaysMoreThanTheStoreAndMoreWithEachTier() {
		long previous = 100;
		for (int tier = 1; tier <= 6; tier++) {
			long pays = SettlerRules.pays(1_000, tier);
			assertTrue(pays > previous || tier == 1, "tier " + tier);
			assertTrue(pays > 1_000);
			previous = pays;
		}
		assertEquals(1_050, SettlerRules.pays(1_000, 1));
		assertEquals(1_300, SettlerRules.pays(1_000, 6));
	}

	@Test
	void aSettlerNeverPaysLessThanTheStoreForACheapItem() {
		assertEquals(1, SettlerRules.pays(1, 1));
		assertEquals(0, SettlerRules.pays(0, 3));
	}

	@Test
	void aSettlerChargesLessThanTheStoreAndLessWithEachTier() {
		long previous = Long.MAX_VALUE;
		for (int tier = 1; tier <= 6; tier++) {
			long charges = SettlerRules.charges(10_000, tier, 0);
			assertTrue(charges < 10_000);
			assertTrue(charges < previous);
			previous = charges;
		}
		assertEquals(9_700, SettlerRules.charges(10_000, 1, 0));
		assertEquals(8_200, SettlerRules.charges(10_000, 6, 0));
	}

	@Test
	void aSettlerNeverChargesMoreThanTheStore() {
		assertEquals(5, SettlerRules.charges(5, 1, 400));
		assertEquals(0, SettlerRules.charges(0, 4, 0));
	}

	@Test
	void buyingFromASettlerAndSellingBackNeverGains() {
		for (int tier = 1; tier <= 6; tier++) {
			for (long store : new long[] {1, 2, 3, 10, 99, 1_000, 123_456}) {
				for (long sellsAt : new long[] {0, 1, store / 4, store / 2, store, store * 2}) {
					long paid = SettlerRules.pays(sellsAt, tier);
					long charged = SettlerRules.charges(store, tier, paid);
					assertTrue(charged <= store, "never over the store");
					assertTrue(charged >= Math.min(store, paid + 1) || charged == store, "tier " + tier + " store " + store + " sells " + sellsAt);
				}
			}
		}
	}

	@Test
	void theDailyLimitGrowsWithTheTier() {
		assertEquals(20_000, SettlerRules.dailyLimit(1));
		assertEquals(120_000, SettlerRules.dailyLimit(6));
	}

	@Test
	void aSettlerPaysOnlyWhatIsLeftOfTheDay() {
		assertEquals(5_000, SettlerRules.payable(5_000, 1, 0));
		assertEquals(5_000, SettlerRules.payable(50_000, 1, 15_000));
		assertEquals(0, SettlerRules.payable(50_000, 1, 20_000));
		assertEquals(0, SettlerRules.payable(50_000, 1, 99_000));
		assertEquals(30_000, SettlerRules.payable(30_000, 2, 10_000));
	}

	@Test
	void onlyAsManyItemsAsFitInWhatIsPayable() {
		assertEquals(10, SettlerRules.affordable(100, 50, 1_050));
		assertEquals(3, SettlerRules.affordable(100, 3, 1_050));
		assertEquals(0, SettlerRules.affordable(100, 3, 99));
		assertEquals(0, SettlerRules.affordable(0, 3, 99));
	}

	@Test
	void aPlayerCannotDrawMoreThanTheLimitOverManySales() {
		long paidToday = 0;
		long unit = SettlerRules.pays(37, 3);
		for (int sale = 0; sale < 1_000; sale++) {
			int count = SettlerRules.affordable(unit, 64, SettlerRules.payable(Long.MAX_VALUE / 4, 3, paidToday));
			paidToday += count * unit;
		}
		assertTrue(paidToday <= SettlerRules.dailyLimit(3));
		assertTrue(paidToday > SettlerRules.dailyLimit(3) - unit);
	}
}
