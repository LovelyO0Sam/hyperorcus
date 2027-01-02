
void FUN_0e06d1b0(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e06d1cc + 0xc) = DAT_0e06d1d0 | *(uint *)(DAT_0e06d1cc + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

