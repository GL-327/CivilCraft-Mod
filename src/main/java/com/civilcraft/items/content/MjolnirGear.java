package com.civilcraft.items.content;

import static com.civilcraft.stats.Stat.DAMAGE;

import com.civilcraft.items.Ability;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Look;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Source;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.mjolnir.Hammer;
import com.civilcraft.items.ability.mjolnir.Mjolnir;
import com.civilcraft.items.ability.mjolnir.Powers;
import net.minecraft.world.item.Items;

/**
 * Mjolnir. There is one in a world. It is not made, sold, dropped or found: it lies on a podium and rises for the worthy.
 * The record that keeps it single is {@link Mjolnir}; what it does in a hand is {@link Powers}.
 */
final class MjolnirGear {
	private MjolnirGear() {
	}

	static void register() {
		Mjolnir.init();
		com.civilcraft.world.copies.valhalla.TrialWorld.init();
		Powers.init();
		CustomItem.of(Hammer.ID, "Mjolnir", ItemKind.MACE, Rarity.MYTHIC)
			.look(Look.of(Items.MACE).model(Hammer.ID))
			.channelled()
			.drawnEmptyWhen(Powers::inTheAir)
			.stats(DAMAGE, 1800)
			.ability(Ability.of("Stormblow", Trigger.ON_HIT, "Every blow brings lightning down on the target and jumps to the enemies near it, weaker with each jump. "
				+ "While you hold it lightning, fire, explosions and falls hurt you far less. Hunger comes slower.", Powers::blow))
			.ability(Ability.of("Spin Up", Trigger.RIGHT_CLICK, "Tap to throw it. It strikes the first thing it meets and comes back. Tap again to call it. "
				+ "Hold to spin up and fly the way you look, on a storm charge that rain and thunder fill.", Powers::press))
			.ability(Ability.of("Storm Call", Trigger.SNEAK_RIGHT_CLICK, "Sneak and tap to call lightning down where you look after a warning. "
				+ "Sneak and hold to call or clear a thunderstorm, which the sky allows once in ten minutes.", Powers::press))
			.lore("&7It will rise for the worthy and for nobody else.", "&7The void took the hall it was lying in.")
			.tier(5).source(Source.EVENT).register();
		ItemTags.file("A hall the void took | Lifted by few", Hammer.ID);
	}
}
