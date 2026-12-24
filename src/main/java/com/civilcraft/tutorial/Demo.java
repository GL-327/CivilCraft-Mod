package com.civilcraft.tutorial;

import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.SimpleEntityElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.List;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Display;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * A turning item and a line about it, three times over, beside a station. Only this player sees it. A Bedrock player gets a dropped
 * item that hangs in the air, since their client does not draw the display.
 */
final class Demo {
	private static final int SWAP_TICKS = 70;

	private record Card(Item item, String title, String line, boolean glint) {
	}

	static final List<Card> ENCHANTS = List.of(
		new Card(Items.DIAMOND_SWORD, "&dSharpness", "&7A sword with it hits harder.", true),
		new Card(Items.DIAMOND_PICKAXE, "&dEfficiency", "&7A pickaxe with it digs faster.", true),
		new Card(Items.DIAMOND_HELMET, "&dProtection", "&7A helmet with it takes less damage.", true));

	static final List<Card> GEAR = List.of(
		new Card(Items.DIAMOND_SWORD, "&cWeapons", "&7They hit hard and many carry an ability.", false),
		new Card(Items.DIAMOND_PICKAXE, "&6Tools", "&7They dig and gather faster as they improve.", false),
		new Card(Items.DIAMOND_CHESTPLATE, "&bArmour", "&7It guards you and each set has a trick of its own.", false));

	private final ServerPlayer player;
	private final PrivateScene scene;
	private final ItemDisplayElement item;
	private final TextDisplayElement text;
	private final @Nullable SimpleEntityElement thing;
	private final List<Card> cards;
	private int age;
	private int turn;

	Demo(ServerPlayer player, Vec3 at, boolean enchants, boolean bedrock) {
		this.player = player;
		this.cards = enchants ? ENCHANTS : GEAR;
		scene = new PrivateScene(player, at);
		item = Displays.fullBright(Displays.item(stack(cards.getFirst()), Xf.at(0, 0, 0).scale(1.6f)));
		item.setViewRange(1f);
		scene.add(item, 0, 2.4, 0);
		text = Displays.fullBright(Displays.text(label(cards.getFirst()), Xf.at(0, 0, 0).scale(1.8f)));
		Displays.billboard(text, Display.BillboardConstraints.CENTER);
		text.setBackground(0xA0101018);
		text.setViewRange(1f);
		scene.add(text, 0, 3.5, 0);
		thing = bedrock ? scene.add(Phantom.thing(stack(cards.getFirst())), 0, 2.4, 0) : null;
	}

	private static ItemStack stack(Card card) {
		ItemStack stack = new ItemStack(card.item());
		if (card.glint()) {
			stack.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true);
		}
		return stack;
	}

	private static net.minecraft.network.chat.Component label(Card card) {
		return Txt.of(card.title() + "\n" + card.line());
	}

	/** Called every few ticks. */
	void tick(int ticks) {
		if (!scene.alive()) {
			return;
		}
		scene.attach();
		age += ticks;
		Displays.tween(item, Xf.at(0, 0, 0).scale(1.6f).rotY(age * 6f), ticks);
		if (age / SWAP_TICKS != turn) {
			turn = age / SWAP_TICKS;
			Card card = cards.get(turn % cards.size());
			item.setItem(stack(card));
			if (thing != null) {
				Phantom.show(thing, stack(card));
			}
			text.setText(label(card));
			Vec3 at = scene.origin().add(0, 2.4, 0);
			player.level().sendParticles(player, ParticleTypes.ENCHANT, false, false, at.x, at.y, at.z, 24, 0.6, 0.6, 0.6, 0.4);
			Sfx.playTo(player, SoundEvents.PLAYER_LEVELUP, 0.2f, 1.2f + 0.2f * (turn % 3));
		}
		scene.push();
	}

	void stop() {
		scene.destroy();
	}
}
