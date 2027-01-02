
void FUN_0e0b2cc8(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e0b2ce4 + 0xc) = DAT_0e0b2ce8 | *(uint *)(DAT_0e0b2ce4 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

