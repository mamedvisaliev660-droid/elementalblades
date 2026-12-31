
package com.elementalblades.v4;

import net.minecraft.entity.player.ServerPlayerEntity;
import net.minecraft.util.ResourceLocation;
import net.minecraftforge.fml.network.NetworkRegistry;
import net.minecraftforge.fml.network.PacketDistributor;
import net.minecraftforge.fml.network.simple.SimpleChannel;

public final class Net {
    public static float clientBreath = 100F;
    public static final SimpleChannel CH = NetworkRegistry.newSimpleChannel(
            new ResourceLocation(Ids.MOD, "v4"), () -> "4", "4"::equals, "4"::equals);

    public static class Breath {
        final float v;
        public Breath(float v) { this.v = v; }
    }
    public static class Switch { }

    public static void init() {
        CH.registerMessage(0, Breath.class, (m, b) -> b.writeFloat(m.v), b -> new Breath(b.readFloat()), (m, c) -> {
            c.get().enqueueWork(() -> clientBreath = m.v);
            c.get().setPacketHandled(true);
        });
        CH.registerMessage(1, Switch.class, (m, b) -> { }, b -> new Switch(), (m, c) -> {
            c.get().enqueueWork(() -> {
                ServerPlayerEntity p = c.get().getSender();
                if (p != null) Kata.next(p);
            });
            c.get().setPacketHandled(true);
        });
    }

    public static void sendBreath(ServerPlayerEntity p, float v) {
        CH.send(PacketDistributor.PLAYER.with(() -> p), new Breath(v));
    }
}
