package com.civilcraft.items.content;

import static com.civilcraft.stats.Stat.CRIT_DAMAGE;
import static com.civilcraft.stats.Stat.DAMAGE;
import static com.civilcraft.stats.Stat.STRENGTH;

import com.civilcraft.items.Ability;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Look;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Source;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.items.ability.songbird.Songbird;
import net.minecraft.world.item.Items;

/**
 * The Songbird's Requiem. A caged bird on a long haft, for one contractor and nobody else. There is no recipe, nothing drops it and no
 * store sells it: an admin hands it out with /cca give. Why it exists is still open (see docs/LORE.md).
 */
final class SongbirdGear {
	private SongbirdGear() {
	}

	static void register() {
		Songbird.init();
		CustomItem.of(Songbird.MACE, "The Songbird's Requiem", ItemKind.MACE, Rarity.MYTHIC)
			.look(Look.of(Items.MACE).model(Songbird.MACE))
			.stats(DAMAGE, 1900, STRENGTH, 180, CRIT_DAMAGE, 90)
			.ability(Ability.of("Crouched Fall", Trigger.PASSIVE, "Crouch in the air and you fall faster, and a slam hits far harder for every block. "
				+ "Land from a crouched fall without hitting anything and the ground takes it back. From a high enough fall it kills you.", Gear::onEvents))
			.ability(Ability.of("Last Note", Trigger.RIGHT_CLICK, "Throws you high into the air in a trail of notes. The fall after it counts as a crouched one.", Songbird::launch))
			.ability(Ability.of("Whistle", Trigger.ON_KILL, "A kill makes it whistle a short tune that does not finish.", use -> false))
			.lore("&7For oceycat. The door was open when it came through.", "&7Something in there sang once.")
			.tier(5).source(Source.EVENT).sell(0).register();
		ItemTags.file("Cage on a haft | Left for one person", Songbird.MACE);
	}
}
