
void FUN_0e070be8(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e070c04 + 0xc) = DAT_0e070c08 | *(uint *)(DAT_0e070c04 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

