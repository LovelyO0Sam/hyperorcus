
void FUN_0e0b390c(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e0b3928 + 0xc) = DAT_0e0b392c | *(uint *)(DAT_0e0b3928 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

