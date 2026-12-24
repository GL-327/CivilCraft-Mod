package com.civilcraft.tutorial;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import com.civilcraft.core.gui.MenuCompass;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.TestItems;
import com.civilcraft.world.labs.Parts;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

class PracticeItemTest {
	@BeforeAll
	static void boot() {
		TestItems.bootstrap();
	}

	@Test
	void aPracticePartIsKnownByItsMarkWithOurPackAndWithout() {
		for (String part : new String[] {Parts.SEGMENT, Parts.LEAF}) {
			for (boolean pack : new boolean[] {true, false}) {
				ItemStack stack = PracticeItem.stack(part, 3, pack);
				assertEquals(part, PracticeItem.part(stack));
				assertEquals(3, stack.getCount());
				assertEquals(part, PracticeItem.part(stack.copyWithCount(1)));
			}
		}
	}

	@Test
	void aPracticePartIsNeverTakenForARealOneOrForTheMenu() {
		ItemStack segment = PracticeItem.stack(Parts.SEGMENT, 1, true);
		assertNotEquals(Parts.SEGMENT, CustomItems.idOf(segment));
		assertFalse(MenuCompass.is(segment));
	}

	@Test
	void nothingElseIsAPracticePart() {
		assertNull(PracticeItem.part(ItemStack.EMPTY));
		assertNull(PracticeItem.part(new ItemStack(Items.ENCHANTED_BOOK)));
		assertNull(PracticeItem.part(new ItemStack(Items.RAW_IRON)));
	}
}
