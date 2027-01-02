
void FUN_0e06d17c(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e06d198 + 0xc) = DAT_0e06d19c | *(uint *)(DAT_0e06d198 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

