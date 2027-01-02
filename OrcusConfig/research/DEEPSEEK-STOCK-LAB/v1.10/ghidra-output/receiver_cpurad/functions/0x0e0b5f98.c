
void FUN_0e0b5f98(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e0b5fb4 + 0xc) = DAT_0e0b5fb8 | *(uint *)(DAT_0e0b5fb4 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

