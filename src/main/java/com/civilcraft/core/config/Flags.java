package com.civilcraft.core.config;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Breaker;
import com.civilcraft.core.Perms;
import com.mojang.brigadier.CommandDispatcher;
import java.io.IOException;
import java.io.InputStream;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;
import java.util.TreeMap;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.commands.suggestions.SuggestionProviders;
import net.minecraft.network.chat.Component;

/**
 * Kill switches. Every true or false setting in the config is a flag: {@code /cca flag name off} changes it at once and writes the
 * file so it survives a restart, so a system that misbehaves can be switched off without a new build. Also {@code /cca version}.
 */
public final class Flags {
	private Flags() {
	}

	public static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> register(dispatcher));
	}

	/** Every boolean setting of a config by name. */
	public static List<String> names(Config config) {
		return new ArrayList<>(fields().keySet());
	}

	public static Boolean get(Config config, String name) {
		Field field = fields().get(name);
		try {
			return field == null ? null : field.getBoolean(config);
		} catch (IllegalAccessException e) {
			return null;
		}
	}

	/** True if the flag exists and was set. */
	public static boolean set(Config config, String name, boolean value) {
		Field field = fields().get(name);
		try {
			if (field == null) {
				return false;
			}
			field.setBoolean(config, value);
			return true;
		} catch (IllegalAccessException e) {
			return false;
		}
	}

	private static TreeMap<String, Field> fields() {
		TreeMap<String, Field> found = new TreeMap<>();
		for (Field field : Config.class.getFields()) {
			if (field.getType() == boolean.class && !Modifier.isStatic(field.getModifiers())) {
				found.put(field.getName(), field);
			}
		}
		return found;
	}

	/** The mod version and the commit it was built from, such as {@code 2.0.0 (a1b2c3d)}. */
	public static String version() {
		String version = FabricLoader.getInstance().getModContainer(CivilCraft.MOD_ID).map(mod -> mod.getMetadata().getVersion().getFriendlyString()).orElse("unknown");
		return version + " (" + hash() + ")";
	}

	static String hash() {
		try (InputStream in = Flags.class.getResourceAsStream("/civilcraft-build.properties")) {
			if (in == null) {
				return "no build stamp";
			}
			Properties stamp = new Properties();
			stamp.load(in);
			return stamp.getProperty("hash", "unknown");
		} catch (IOException e) {
			return "unknown";
		}
	}

	private static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
		dispatcher.register(Commands.literal("cca")
			.then(Commands.literal("version").requires(Perms.admin()).executes(context -> {
				Config config = Config.get();
				List<String> off = new ArrayList<>();
				for (String name : names(config)) {
					if (Boolean.FALSE.equals(get(config, name))) {
						off.add(name);
					}
				}
				say(context.getSource(), "CivilCraft " + version() + ". Switched off: " + (off.isEmpty() ? "nothing" : String.join(", ", off))
					+ ". Paused by the circuit breaker: " + (Breaker.tripped().isEmpty() ? "nothing" : String.join(", ", Breaker.tripped())) + ".");
				return 1;
			}))
			.then(Commands.literal("flag").requires(Perms.admin())
				.executes(context -> {
					say(context.getSource(), names(Config.get()).size() + " flags. /cca flag <name> shows one and /cca flag <name> on|off changes it. Use /cca version to see what is off.");
					return 1;
				})
				.then(Commands.argument("name", StringArgument.word())
					.suggests(SuggestionProviders.serverOnly((server, context, builder) -> SuggestionContext.suggest(names(Config.get()), builder)))
					.executes(context -> {
						String name = StringArgument.getString(context, "name");
						Boolean now = get(Config.get(), name);
						say(context.getSource(), now == null ? "There is no flag called " + name + "." : name + " is " + (now ? "on" : "off") + ".");
						return now == null ? 0 : 1;
					})
					.then(Commands.literal("on").executes(context -> change(context.getSource(), StringArgument.getString(context, "name"), true)))
					.then(Commands.literal("off").executes(context -> change(context.getSource(), StringArgument.getString(context, "name"), false))))));
	}

	private static int change(CommandSourceStack source, String name, boolean value) {
		if (!set(Config.get(), name, value)) {
			say(source, "There is no flag called " + name + ".");
			return 0;
		}
		boolean saved = Config.save();
		say(source, name + " is " + (value ? "on" : "off") + " now" + (saved ? " and the config file says so." : ", but the config file could not be written."));
		CivilCraft.LOGGER.info("Flag {} set to {} by {}", name, value, source.getTextName());
		return saved ? 1 : 0;
	}

	private static void say(CommandSourceStack source, String text) {
		source.sendSystemMessage(Component.literal(text));
	}
}
