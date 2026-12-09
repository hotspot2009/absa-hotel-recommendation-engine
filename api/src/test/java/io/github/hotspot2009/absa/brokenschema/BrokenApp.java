package io.github.hotspot2009.absa.brokenschema;

import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;

/** Outside the app's package on purpose, so the real tests never scan it. Scans only BrokenHotel. */
@SpringBootConfiguration
@EnableAutoConfiguration
public class BrokenApp {
}
