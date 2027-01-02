
void FUN_0e076494(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e0764b0 + 0xc) = DAT_0e0764b4 | *(uint *)(DAT_0e0764b0 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

