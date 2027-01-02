
void FUN_0e07646c(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e076488 + 0xc) = DAT_0e07648c | *(uint *)(DAT_0e076488 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

