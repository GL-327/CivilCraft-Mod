package com.civilcraft.core.death;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.TestItems;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.junit.jupiter.api.Test;

class DeathChoiceTest {
	@Test
	void theTalismanWaitsThreeHoursThirtyThreeMinutesThirtyThreeSecondsAndThirtyThreeMilliseconds() {
		assertEquals(3 * 3_600_000L + 33 * 60_000L + 33 * 1_000L + 33, DeathChoice.TALISMAN_COOLDOWN_MS);
		assertEquals(12_813_033L, DeathChoice.TALISMAN_COOLDOWN_MS);
	}

	@Test
	void keepingEverythingCostsAQuarterOfThePurseAndATenthOfTheBank() {
		assertEquals(25, DeathChoice.PURSE_PERCENT);
		assertEquals(10, DeathChoice.BANK_PERCENT);
	}

	@Test
	void theTimeToAnswerRunsFromWhenTheQuestionFirstReachedThePlayer() {
		assertFalse(DeathChoice.expired(0, 10_000_000L, 180));
		assertFalse(DeathChoice.expired(1_000, 1_000 + 180_000L, 180));
		assertTrue(DeathChoice.expired(1_000, 1_001 + 180_000L, 180));
	}

	@Test
	void nobodyIsAskedToPayForWhatIsWorthNothing() {
		TestItems.bootstrap();
		DeathChoice.leaveOut(stack -> stack.is(Items.POISONOUS_POTATO));
		assertFalse(DeathChoice.asksAbout(new ItemStack(Items.POISONOUS_POTATO)));
		assertTrue(DeathChoice.asksAbout(new ItemStack(Items.DIAMOND)));
	}

	@Test
	void aBedrockPlayerWaitsLongerBeforeTheFirstTry() {
		assertEquals(10, DeathChoice.firstDelay(10, false, 50));
		assertEquals(60, DeathChoice.firstDelay(10, true, 50));
		assertEquals(40, DeathChoice.firstDelay(40, true, -5));
	}
}
