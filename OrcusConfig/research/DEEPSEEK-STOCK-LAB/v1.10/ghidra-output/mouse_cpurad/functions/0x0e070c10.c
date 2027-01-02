
void FUN_0e070c10(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e070c2c + 0xc) = DAT_0e070c30 | *(uint *)(DAT_0e070c2c + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

