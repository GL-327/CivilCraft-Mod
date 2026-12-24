package com.civilcraft.fishing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class SizingTest {
	private static final Fish PIKE = FishCatalog.byId("pike");

	@Test
	void sizesStayInsideTheSpeciesRange() {
		for (double roll = 0; roll <= 1.0001; roll += 0.05) {
			for (double bonus : new double[] {0, 0.3, 1}) {
				Sizing.Size size = Sizing.roll(PIKE, roll, roll, bonus);
				assertTrue(size.cm() >= PIKE.minCm && size.cm() <= PIKE.maxCm);
				assertTrue(size.kg() >= PIKE.minKg - 1e-9 && size.kg() <= PIKE.maxKg + 1e-9);
			}
		}
	}

	@Test
	void bigOnesAreRareAndBonusPushesUp() {
		assertEquals(PIKE.minCm, Sizing.roll(PIKE, 0, 0.5, 0).cm());
		assertEquals(PIKE.maxCm, Sizing.roll(PIKE, 1, 0.5, 0).cm());
		assertTrue(Sizing.roll(PIKE, 0.5, 0.5, 0).fraction() < 0.3);
		assertTrue(Sizing.roll(PIKE, 0.5, 0.5, 0.3).fraction() > Sizing.roll(PIKE, 0.5, 0.5, 0).fraction());
		assertFalse(Sizing.roll(PIKE, 0.9, 0.5, 0).trophy());
		assertTrue(Sizing.roll(PIKE, 0.99, 0.5, 0).trophy());
		int trophies = 0;
		for (int i = 0; i < 1000; i++) {
			trophies += Sizing.roll(PIKE, i / 1000.0, 0.5, 0).trophy() ? 1 : 0;
		}
		assertTrue(trophies < 100, "a trophy should be about one in twenty");
	}

	@Test
	void longerIsHeavierAndWorthMore() {
		Sizing.Size small = Sizing.roll(PIKE, 0.2, 0.5, 0);
		Sizing.Size large = Sizing.roll(PIKE, 0.8, 0.5, 0);
		assertTrue(large.grams() > small.grams());
		assertTrue(Sizing.value(PIKE, large) > Sizing.value(PIKE, small));
		assertEquals(PIKE.value, Sizing.value(PIKE, new Sizing.Size(0, 0, 0.5)));
		assertTrue(Sizing.valueFactor(new Sizing.Size(0, 0, 0.95)) > 1.5);
	}

	@Test
	void textReadsPlainly() {
		assertEquals("420 g", Sizing.mass(420));
		assertEquals("2.5 kg", Sizing.mass(2_500));
		assertEquals("48 kg", Sizing.mass(48_200));
		assertEquals("52 cm", Sizing.length(52));
		assertEquals("1.40 m", Sizing.length(140));
	}

	@Test
	void theBookKeepsTheBestOfEachSpecies() {
		AnglerBook book = new AnglerBook();
		Sizing.Size first = new Sizing.Size(60, 2_000, 0.3);
		AnglerBook.Result one = book.record(PIKE, first);
		assertTrue(one.first() && !one.record());
		AnglerBook.Result two = book.record(PIKE, new Sizing.Size(80, 1_500, 0.5));
		assertTrue(two.longest() && !two.heaviest() && !two.first());
		AnglerBook.Result three = book.record(PIKE, new Sizing.Size(120, 9_000, 0.95));
		assertTrue(three.record() && three.trophy());
		assertEquals(3, book.caught("pike"));
		assertEquals(120, book.species.get("pike").bestCm);
		assertEquals(9_000, book.species.get("pike").bestGrams);
		assertEquals(1, book.species.get("pike").trophies);
		assertEquals(1, book.kinds());
		assertEquals(3, book.totalCaught());
	}
}
