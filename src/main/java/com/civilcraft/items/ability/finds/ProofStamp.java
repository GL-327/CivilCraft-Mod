package com.civilcraft.items.ability.finds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ItemData;
import com.civilcraft.items.Tooltips;
import com.civilcraft.items.ability.Clicks;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.entity.SignTextSlot;
import net.minecraft.world.phys.Vec3;

/**
 * Proof Stamp: takes the words off one sign and prints them on as many others as somebody likes, with their colour and their glow. Only the
 * words go over. What a sign does when it is clicked stays with that sign.
 */
final class ProofStamp {
	private static final String LINE = "line_";
	private static final String COLOUR = "colour";
	private static final String GLOWS = "glows";
	private static final int LINES = 4;

	private ProofStamp() {
	}

	static void init() {
		Clicks.over(Finds.STAMP, (level, pos) -> level.getBlockEntity(pos) instanceof SignBlockEntity);
		Tooltips.addSection(Tooltips.LORE - 1, (stack, item, viewer, out) -> {
			if (!item.id().equals(Finds.STAMP)) {
				return;
			}
			List<String> lines = lines(stack);
			if (lines.isEmpty()) {
				out.add(Txt.of("&7It is clean."));
				return;
			}
			out.add(Txt.of("&7It prints:"));
			lines.stream().filter(line -> !line.isBlank()).forEach(line -> out.add(Component.literal("  " + line)));
		});
	}

	/** What it prints, four lines, or nothing while it is clean. */
	static List<String> lines(ItemStack stamp) {
		CompoundTag extra = ItemData.of(stamp).extra();
		List<String> lines = new ArrayList<>();
		if (extra.contains(LINE + 0)) {
			for (int i = 0; i < LINES; i++) {
				lines.add(extra.getStringOr(LINE + i, ""));
			}
		}
		return lines;
	}

	static boolean use(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		BlockPos pos = use.context().block();
		if (pos == null || !(level.getBlockEntity(pos) instanceof SignBlockEntity sign)) {
			return City.refuse(player, "Click a sign with it.");
		}
		SignTextSlot side = sign.getSlotPlayerIsFacing(player);
		return lines(use.stack()).isEmpty() ? take(player, use.stack(), sign, side) : print(player, use.stack(), sign, side);
	}

	private static boolean take(ServerPlayer player, ItemStack stamp, SignBlockEntity sign, SignTextSlot side) {
		SignText text = sign.getText(side);
		if (!text.hasMessage(false)) {
			return City.refuse(player, "There is nothing on that sign.");
		}
		List<Component> words = text.getMessages(false);
		ItemData.editExtra(stamp, tag -> {
			for (int i = 0; i < LINES; i++) {
				tag.putString(LINE + i, i < words.size() ? words.get(i).getString() : "");
			}
			tag.putString(COLOUR, text.getColor().getSerializedName());
			tag.putBoolean(GLOWS, text.hasGlowingText());
		});
		mark(player.level(), sign.getBlockPos(), 1.5f);
		City.tell(player, "&fThe stamp has it. &7Click another sign to print it there.");
		return true;
	}

	private static boolean print(ServerPlayer player, ItemStack stamp, SignBlockEntity sign, SignTextSlot side) {
		if (!Protection.allow(player, Action.PLACE, sign.getBlockPos())) {
			return false;
		}
		if (sign.isWaxed()) {
			return City.refuse(player, "That sign is waxed. Nothing sticks to it.");
		}
		CompoundTag extra = ItemData.of(stamp).extra();
		List<Component> words = new ArrayList<>();
		lines(stamp).forEach(line -> words.add(Component.literal(line)));
		SignText text = new SignText(words, words, DyeColor.byName(extra.getStringOr(COLOUR, "black"), DyeColor.BLACK), extra.getBooleanOr(GLOWS, false));
		if (text.equals(sign.getText(side))) {
			return City.refuse(player, "It says that already. Sneak and click to wash the stamp.");
		}
		sign.setText(text, side);
		sign.setChanged();
		player.level().sendBlockUpdated(sign.getBlockPos(), sign.getBlockState(), sign.getBlockState(), Block.UPDATE_CLIENTS);
		mark(player.level(), sign.getBlockPos(), 0.9f);
		return true;
	}

	static boolean wash(AbilityUse use) {
		if (lines(use.stack()).isEmpty()) {
			return City.refuse(use.player(), "It is clean already.");
		}
		ItemData.editExtra(use.stack(), tag -> {
			for (int i = 0; i < LINES; i++) {
				tag.remove(LINE + i);
			}
			tag.remove(COLOUR);
			tag.remove(GLOWS);
		});
		Sfx.play(use.level(), use.player().position(), City.sound("block.slime_block.step"), 0.8f, 1.6f);
		City.tell(use.player(), "&fThe stamp is clean. &7Click a sign to take its words.");
		return true;
	}

	private static void mark(ServerLevel level, BlockPos pos, float pitch) {
		Vec3 at = Vec3.atCenterOf(pos);
		level.sendParticles(ParticleTypes.SQUID_INK, at.x, at.y, at.z, 4, 0.25, 0.15, 0.25, 0.01);
		Sfx.play(level, at, SoundEvents.UI_CARTOGRAPHY_TABLE_TAKE_RESULT, 0.9f, pitch);
	}
}
