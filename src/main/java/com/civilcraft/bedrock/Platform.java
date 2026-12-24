package com.civilcraft.bedrock;

import com.civilcraft.core.config.Config;
import com.civilcraft.mixin.ClientDebugInfoAccessor;
import java.util.Locale;
import java.util.Map;
import net.minecraft.server.level.ServerPlayer;
import org.jspecify.annotations.Nullable;

/**
 * Which platform a player is on. Bedrock and console players join through Geyser, which announces itself in the client
 * brand the client sends while joining. An admin can set one player by hand, which beats the brand.
 */
public final class Platform {
	static final String BEDROCK = "bedrock";
	static final String JAVA = "java";
	static final String AUTO = "auto";
	private static final String GEYSER = "geyser";

	private Platform() {
	}

	/** True for a player who joined through Geyser, or who an admin set to Bedrock. */
	public static boolean isBedrock(ServerPlayer player) {
		return decide(brand(player), forced(player));
	}

	/** True when the Bedrock help is on and this player is on Bedrock. */
	public static boolean assisted(ServerPlayer player) {
		return Config.get().bedrockHelp && isBedrock(player);
	}

	/** What the client called itself, or null before it said. */
	public static @Nullable String brand(ServerPlayer player) {
		return ((ClientDebugInfoAccessor) player.connection.debugInfo()).civilcraft$brand();
	}

	/** An admin's word for this player: "bedrock", "java" or null for none. */
	public static @Nullable String forced(ServerPlayer player) {
		Map<String, String> set = Config.get().platformOverrides;
		if (set.isEmpty()) {
			return null;
		}
		String found = set.get(player.getStringUUID());
		return found != null ? found : set.get(player.getGameProfile().name().toLowerCase(Locale.ROOT));
	}

	/** Sets or clears the admin's word for a player. Anything but "bedrock" or "java" clears it. */
	public static void force(ServerPlayer player, String platform) {
		Map<String, String> set = Config.get().platformOverrides;
		set.remove(player.getStringUUID());
		set.remove(player.getGameProfile().name().toLowerCase(Locale.ROOT));
		if (BEDROCK.equals(platform) || JAVA.equals(platform)) {
			set.put(player.getStringUUID(), platform);
		}
		Config.save();
	}

	/** The answer for a brand and an admin's word. The word wins; without one the brand has to be Geyser's. */
	static boolean decide(@Nullable String brand, @Nullable String forced) {
		if (BEDROCK.equalsIgnoreCase(forced)) {
			return true;
		}
		if (JAVA.equalsIgnoreCase(forced)) {
			return false;
		}
		return brand != null && brand.toLowerCase(Locale.ROOT).contains(GEYSER);
	}
}
