package com.civilcraft.issue;

import com.civilcraft.core.config.Flags;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.items.CustomItems;
import com.civilcraft.level.LevelMath;
import com.civilcraft.level.PlayerLevels;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import eu.pb4.sgui.api.SguiUtils;
import eu.pb4.sgui.api.gui.SimpleGui;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/** Reads everything about a player and the moment they typed the report, so the fixer sees what they saw. */
final class IssueCapture {
	private static final int LOG_LINES = 40;
	private static final int MOB_RANGE = 20;

	private IssueCapture() {
	}

	static Issue of(ServerPlayer player, int id, String text, boolean log) {
		Issue issue = new Issue();
		issue.id = id;
		issue.time = Instant.now().toString();
		issue.player = player.getPlainTextName();
		issue.uuid = player.getUUID().toString();
		issue.text = text;
		issue.log = log;
		issue.mode = player.isSpectator() ? "spectator" : player.isCreative() ? "creative" : "survival or adventure";
		ServerLevel level = player.level();
		Copy copy = Copies.of(level);
		issue.where = copy != null ? "copy " + copy.label : level.dimension().identifier().toString();
		issue.position = String.format(Locale.ROOT, "%.1f, %.1f, %.1f facing %.0f %.0f", player.getX(), player.getY(), player.getZ(), player.getYRot(), player.getXRot());
		issue.held = describe(player.getMainHandItem());
		issue.offhand = describe(player.getOffhandItem());
		for (EquipmentSlot slot : new EquipmentSlot[] {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}) {
			issue.armour.add(slot.getName() + ": " + describe(player.getItemBySlot(slot)));
		}
		if (player.containerMenu != player.inventoryMenu) {
			Issue.Container container = new Issue.Container();
			container.title = SguiUtils.getCurrentGui(player) instanceof SimpleGui menu && menu.getTitle() != null ? menu.getTitle().getString() : "a container";
			int menuSlots = Math.max(0, player.containerMenu.slots.size() - 36);
			for (int i = 0; i < menuSlots; i++) {
				Slot slot = player.containerMenu.slots.get(i);
				if (!slot.getItem().isEmpty()) {
					container.slots.add("slot " + i + " " + describe(slot.getItem()));
				}
			}
			issue.container = container;
		}
		issue.serverLog = tail(FabricLoader.getInstance().getGameDir().resolve("logs").resolve("latest.log"), LOG_LINES);
		issue.health = String.format(Locale.ROOT, "%.1f of %.1f", player.getHealth(), player.getMaxHealth());
		issue.level = player.experienceLevel;
		int points = PlayerLevels.savedPoints(Profiles.of(player));
		issue.fileLevel = points < 0 ? 1 : LevelMath.levelFor(points);
		for (MobEffectInstance effect : player.getActiveEffects()) {
			issue.effects.add(effect.getEffect().getRegisteredName() + " " + (effect.getAmplifier() + 1) + " for " + effect.getDuration() / 20 + "s");
		}
		for (Mob mob : level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(MOB_RANGE))) {
			var profile = Mobs.storedProfile(mob);
			if (profile != null) {
				issue.mobs.add(profile.typeId() + " " + Math.round(mob.distanceTo(player)) + " blocks");
			}
		}
		issue.commands.addAll(CommandLog.recent(player.getUUID()));
		issue.version = Flags.version();
		return issue;
	}

	/** An item in one line: its id, its own id if it is the mod's, its name, its model and the first lines of its lore. */
	static String describe(ItemStack stack) {
		if (stack.isEmpty()) {
			return "empty";
		}
		StringBuilder out = new StringBuilder(BuiltInRegistries.ITEM.getKey(stack.getItem()).toString());
		String custom = CustomItems.idOf(stack);
		if (custom != null) {
			out.append(" custom=").append(custom);
		}
		out.append(" name=\"").append(stack.getHoverName().getString()).append("\" x").append(stack.getCount());
		var model = stack.get(DataComponents.ITEM_MODEL);
		if (model != null) {
			out.append(" model=").append(model);
		}
		var lore = stack.get(DataComponents.LORE);
		if (lore != null && !lore.lines().isEmpty()) {
			out.append(" lore=\"").append(lore.lines().stream().limit(3).map(line -> line.getString()).reduce((a, b) -> a + " / " + b).orElse("")).append("\"");
		}
		return out.toString();
	}

	static List<String> tail(Path file, int count) {
		try {
			if (Files.exists(file)) {
				List<String> lines = Files.readAllLines(file, StandardCharsets.UTF_8);
				return new ArrayList<>(lines.subList(Math.max(0, lines.size() - count), lines.size()));
			}
		} catch (IOException | RuntimeException e) {
			return new ArrayList<>(List.of("(the log could not be read)"));
		}
		return new ArrayList<>();
	}
}
