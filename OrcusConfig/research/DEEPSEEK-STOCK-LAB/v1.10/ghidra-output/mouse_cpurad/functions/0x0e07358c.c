
void FUN_0e07358c(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e0735a8 + 0xc) = DAT_0e0735ac | *(uint *)(DAT_0e0735a8 + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

